from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from .db import (
    clear_briefs,
    count_briefs,
    count_search,
    fetch_brief_by_id,
    fetch_briefs_page,
    fetch_search_page,
)
from .keyboards import get_admin_clear_confirm_menu, get_admin_panel_menu, get_briefs_page_menu, get_back_menu, \
    get_branch_menu
from .states import AdminStates
from .utils import decrypt_optional, encryption_enabled, format_briefs_list, is_admin_message

admin_router = Router()

PAGE_SIZE = 5


@admin_router.message(Command("mainadminmenu"))
async def cmd_admin(message: Message):
    if not is_admin_message(message):
        await message.answer("Access denied.")
        return
    await message.answer("Admin panel:", reply_markup=get_admin_panel_menu())


@admin_router.callback_query(F.data == "admin_panel")
async def admin_panel(query: CallbackQuery, state: FSMContext):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    await state.clear()
    if query.message:
        await query.message.answer("Admin panel:", reply_markup=get_admin_panel_menu())
    await query.answer()


@admin_router.callback_query(F.data == "admin_back")
async def admin_back_handler(query: CallbackQuery, state: FSMContext):
    await state.clear()
    await query.message.answer(
        f"Back to main menu. Start from begin",
        reply_markup=get_branch_menu(show_admin_panel=is_admin_message(query.message)),
    )


@admin_router.callback_query(F.data.startswith("admin_briefs:"))
async def admin_briefs_page(query: CallbackQuery):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    page_str = query.data.split(":", 1)[1]
    if not page_str.isdigit():
        await query.answer("Invalid page.", show_alert=True)
        return
    page = int(page_str)
    if page < 1:
        page = 1
    total = await count_briefs()
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    if page > total_pages:
        page = total_pages
    offset = (page - 1) * PAGE_SIZE
    records = await fetch_briefs_page(PAGE_SIZE, offset)
    text = format_briefs_list(records, f"Briefs page {page}/{total_pages}")
    brief_ids = [r["id"] for r in records]
    if query.message:
        await query.message.answer(
            text,
            reply_markup=get_briefs_page_menu(page, total_pages, brief_ids, "admin_briefs"),
        )
    await query.answer()


@admin_router.callback_query(F.data == "admin_search")
async def admin_search_start(query: CallbackQuery, state: FSMContext):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    await state.set_state(AdminStates.search_term)
    if query.message:
        await query.message.answer("Send text to search in briefs:")
    await query.answer()


@admin_router.callback_query(F.data == "admin_clear_db")
async def admin_clear_db(query: CallbackQuery):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    if query.message:
        await query.message.answer(
            "This will permanently delete all briefs from the database.\nAre you sure?",
            reply_markup=get_admin_clear_confirm_menu(),
        )
    await query.answer()


@admin_router.callback_query(F.data == "admin_clear_db_confirm")
async def admin_clear_db_confirm(query: CallbackQuery):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    await clear_briefs()
    if query.message:
        await query.message.answer("Database cleared.", reply_markup=get_admin_panel_menu())
    await query.answer()


@admin_router.message(AdminStates.search_term)
async def admin_search_term(message: Message, state: FSMContext):
    if not is_admin_message(message):
        await message.answer("Access denied.")
        return
    term = (message.text or "").strip()
    if not term:
        await message.answer("Send a non-empty search text.")
        return
    if encryption_enabled():
        await message.answer("Search is limited to name/username or exact contact match.")
    await state.update_data(search_term=term)
    total = await count_search(term)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    records = await fetch_search_page(term, PAGE_SIZE, 0)
    text = format_briefs_list(records, f"Search results ({term}) page 1/{total_pages}")
    brief_ids = [r["id"] for r in records]
    await message.answer(
        text,
        reply_markup=get_briefs_page_menu(1, total_pages, brief_ids, "admin_search_page"),
    )


@admin_router.callback_query(F.data.startswith("admin_search_page:"))
async def admin_search_page(query: CallbackQuery, state: FSMContext):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    data = await state.get_data()
    term = data.get("search_term")
    if not term:
        await query.answer("Search term missing. Start search again.", show_alert=True)
        return
    page_str = query.data.split(":", 1)[1]
    if not page_str.isdigit():
        await query.answer("Invalid page.", show_alert=True)
        return
    page = int(page_str)
    if page < 1:
        page = 1
    total = await count_search(term)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    if page > total_pages:
        page = total_pages
    offset = (page - 1) * PAGE_SIZE
    records = await fetch_search_page(term, PAGE_SIZE, offset)
    text = format_briefs_list(records, f"Search results ({term}) page {page}/{total_pages}")
    brief_ids = [r["id"] for r in records]
    if query.message:
        await query.message.answer(
            text,
            reply_markup=get_briefs_page_menu(page, total_pages, brief_ids, "admin_search_page"),
        )
    await query.answer()


@admin_router.callback_query(F.data.startswith("brief_view:"))
async def admin_brief_view(query: CallbackQuery):
    if not is_admin_message(query.message):
        await query.answer("Access denied.", show_alert=True)
        return
    brief_id_str = query.data.split(":", 1)[1]
    if not brief_id_str.isdigit():
        await query.answer("Invalid brief id.", show_alert=True)
        return
    brief_id = int(brief_id_str)
    rec = await fetch_brief_by_id(brief_id)
    if not rec:
        await query.answer("Brief not found.", show_alert=True)
        return
    ts = rec["timestamp"].astimezone().strftime("%d.%m.%Y %H:%M %Z")
    contact = decrypt_optional(rec["contact"])
    description = decrypt_optional(rec["description"])
    text = (
        f"Brief #{rec['id']}\n"
        f"Time: {ts}\n"
        f"User ID: {rec['user_id']}\n"
        f"Username: @{rec['username'] or '-'}\n"
        f"Name: {rec['name'] or '-'}\n"
        f"Contact: {contact or '-'}\n"
        f"Description: {description or '-'}"
    )
    if query.message:
        await query.message.answer(
            text,
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text="Back to admin panel", callback_data="admin_panel")]]
            ),
        )
    await query.answer()
