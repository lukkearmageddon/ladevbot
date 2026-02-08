from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup


def get_branch_menu(show_admin_panel: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="Мои Услуги 💼", callback_data="services")],
        [InlineKeyboardButton(text="Контакты 📲", callback_data="contact")],
        [InlineKeyboardButton(text="Заполнить Бриф 📋", callback_data="brief")],
    ]
    if show_admin_panel:
        rows.append([InlineKeyboardButton(text="Admin panel", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_admin_panel_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Briefs (recent)", callback_data="admin_briefs:1")],
        [InlineKeyboardButton(text="Search briefs", callback_data="admin_search")],
        [InlineKeyboardButton(text="Clear database", callback_data="admin_clear_db")],
        [InlineKeyboardButton(text="Back to main panel", callback_data="admin_back")],
    ])


def get_admin_clear_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Yes, clear database", callback_data="admin_clear_db_confirm")],
        [InlineKeyboardButton(text="❌ Cancel ❌", callback_data="admin_panel")],
    ])


def get_briefs_page_menu(page: int, total_pages: int, brief_ids: list[int], prefix: str) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for brief_id in brief_ids:
        rows.append([InlineKeyboardButton(text=f"Open brief #{brief_id}", callback_data=f"brief_view:{brief_id}")])
    nav: list[InlineKeyboardButton] = []
    if page > 1:
        nav.append(InlineKeyboardButton(text="Prev", callback_data=f"{prefix}:{page - 1}"))
    if page < total_pages:
        nav.append(InlineKeyboardButton(text="Next", callback_data=f"{prefix}:{page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton(text="Back to admin panel", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_brief_confirm_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Подтвердить ✅", callback_data="brief_confirm")],
        [InlineKeyboardButton(text="Отредактировать бриф ✏️", callback_data="brief_edit")],
        [InlineKeyboardButton(text="Отменить ❌", callback_data="brief_cancel")],
    ])


def get_brief_edit_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Имя 👀", callback_data="edit_name")],
        [InlineKeyboardButton(text="Контактные данные 📲", callback_data="edit_contact")],
        [InlineKeyboardButton(text="Описание проекта 📝", callback_data="edit_description")],
        [InlineKeyboardButton(text="Вернуться 👈", callback_data="edit_back")],
    ])


def get_confirmation_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Да ✅"), KeyboardButton(text="Нет ❌")],
            [KeyboardButton(text="Назад")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def get_back_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Назад")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
