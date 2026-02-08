from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, ReplyKeyboardRemove

from .db import save_brief_to_db
from .keyboards import (
    get_back_menu,
    get_branch_menu,
    get_brief_confirm_menu,
    get_brief_edit_menu,
    get_confirmation_menu,
)
from .states import BriefStates
from .utils import admin_chat_id, build_brief_summary, is_admin_message

user_router = Router()


@user_router.message(F.text == "Назад")
async def back_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    user_name = message.from_user.username or message.from_user or "User"
    await message.answer(
        f"Супер, {user_name}! Чем могу помочь?",
        reply_markup=get_branch_menu(show_admin_panel=is_admin_message(message)),
    )


@user_router.message(Command(commands=["start"]))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user_name = message.from_user.username or message.from_user or "User"
    text = (
        f"Привет, {user_name} 🙌🏻.\n"
        f"Я помогу вам быстро получить результат:\n"
        f"💻 Сайты на конструкторе Tilda,\n"
        f"🤖 Телеграм бота или автоматизация продаж.\n"
        f"Можем сразу собрать бриф — это ускорит расчет и сроки.\n"
    )
    text2 = "Выберите, что вас интересует:"
    await message.answer(text)
    await message.answer(text2, reply_markup=get_branch_menu(show_admin_panel=is_admin_message(message)))


@user_router.callback_query(F.data == "back_to_start")
async def back_to_start(query: CallbackQuery, state: FSMContext):
    if query.message:
        await state.clear()
        user_name = query.from_user.username or query.from_user or "User"
        await query.message.answer(
            f"Хорошо, {user_name}! Чем могу помочь?",
            reply_markup=get_branch_menu(show_admin_panel=is_admin_message(query.message)),
        )
    await query.answer()

@user_router.callback_query(F.data == "services")
async def cb_services(query: CallbackQuery, state: FSMContext):
    if query.message:
        await query.message.answer(
            "Отлично! Что именно нужно?",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="TG-боты 🤖", callback_data="svc_tgbot")],
                    [InlineKeyboardButton(text="Сайт 🌐", callback_data="svc_sites")],
                    [InlineKeyboardButton(text="Автоматизация продаж 💰", callback_data="svc_sales")],
                    [InlineKeyboardButton(text="Назад ⬅️", callback_data="back_to_start")],
                ]
            ),
        )
    await query.answer()


@user_router.callback_query(F.data == "svc_tgbot")
async def svc_tgbot(query: CallbackQuery, state: FSMContext):
    if query.message:
        await query.message.answer(
            "Круто! бот в телеграме — отличный способ автоматизировать общение и продажи.\n"
            "Давайте заполним бриф, чтобы я предложил лучшее решение.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="Заполнить бриф ✏️", callback_data="brief")],
                    [InlineKeyboardButton(text="Вернуться назад ⬅️", callback_data="services")],
                ]
            ),
        )
    await query.answer()


@user_router.callback_query(F.data == "svc_sites")
async def svc_sites(query: CallbackQuery, state: FSMContext):
    if query.message:
        await query.message.answer(
            "Делаю сайты под задачи вашего бизнеса:\n"
            "- Лендинг\n"
            "- Многостраничный\n"
            "- Онлайн-магазин\n"
            "- Онлайн-школа\n\n"
            "Заполните бриф, а я подберу оптимальный для вас вариант и сроки.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="Заполнить бриф ✏️", callback_data="brief")],
                    [InlineKeyboardButton(text="Вернуться назад ⬅️", callback_data="services")],
                ]
            ),
        )
    await query.answer()


@user_router.callback_query(F.data == "svc_sales")
async def svc_sales(query: CallbackQuery, state: FSMContext):
    if query.message:
        await query.message.answer(
            f"Автоматизация продаж = больше заявок при меньших затратах.\n"
            "Давайте заполним бриф — предложу лучший вариант.\n"
            "Чем подробнее расскажите о вашем бизнесе и что вы хотите улучшить,\n"
            "тем точнее я смогу сформировать стоимость и сроки работы",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="Заполнить бриф ✏️", callback_data="brief")],
                    [InlineKeyboardButton(text="Вернуться назад ⬅️", callback_data="services")],
                ]
            ),
        )
    await query.answer()


@user_router.callback_query(F.data == "contact")
async def cb_contact(query: CallbackQuery, state: FSMContext):
    if query.message:
        await query.message.answer(
            "Мои контакты:\nEmail: contact@ladev.eu\nTelegram: @botfather\n\n"
            "Если хотите, оставьте контакты — свяжусь и предложу решение под ваши цели.",
            reply_markup=get_confirmation_menu(),
        )
    await query.answer()


@user_router.message(F.text.startswith("Да"))
async def confirmation_handler(message: Message, state: FSMContext) -> None:
    await state.set_state(BriefStates.bf_name)
    await message.answer(
        "Отлично! Пара вопросов — и смогу предложить точное решение.\nКак вас зовут?",
        reply_markup=get_back_menu(),
    )

@user_router.message(F.text.startswith("Нет"))
async def confirmation_decline(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Понял. Если передумаете — всегда можно вернуться к брифу.",
        reply_markup=get_branch_menu(show_admin_panel=is_admin_message(message)),
    )


@user_router.callback_query(F.data == "brief")
async def cb_brief_start(query: CallbackQuery, state: FSMContext):
    await state.set_state(BriefStates.bf_name)
    if query.message:
        await query.message.answer(
            "Отлично! Пара вопросов — и смогу предложить точное решение.\nКак вас зовут?",
            reply_markup=get_back_menu(),
        )
    await query.answer()


@user_router.message(BriefStates.bf_name)
async def brief_name(message: Message, state: FSMContext):
    if message.text and len(message.text) > 100:
        await message.answer("Имя слишком длинное (макс 100 символов). Напишите короче.")
        return
    await state.update_data(name=message.text)
    await state.set_state(BriefStates.bf_contact)
    await message.answer(
        "Спасибо! Как с вами связаться (telegram, instagram или email)?",
        reply_markup=get_back_menu(),
    )


@user_router.message(BriefStates.bf_contact)
async def brief_contact(message: Message, state: FSMContext):
    if message.text and len(message.text) > 200:
        await message.answer("Контакт слишком длинный (макс 200 символов). Напишите короче.")
        return
    await state.update_data(contact=message.text)
    await state.set_state(BriefStates.bf_description)
    await message.answer(
        "Кратко опишите проект или цели (что хотите получить/достичь в итоге сотрудничества).",
        reply_markup=get_back_menu(),
    )


@user_router.message(BriefStates.bf_description)
async def brief_description(message: Message, state: FSMContext):
    if message.text and len(message.text) > 2000:
        await message.answer("Описание слишком длинное (макс 2000 символов). Напишите короче.")
        return
    await state.update_data(description=message.text)
    await state.update_data(user_id=message.from_user.id if message.from_user else None)
    await state.update_data(username=message.from_user.username if message.from_user else None)
    timestamp_dt = datetime.now().astimezone()
    timestamp = timestamp_dt.strftime("%d.%m.%Y %H:%M %Z")
    await state.update_data(timestamp=timestamp, timestamp_dt=timestamp_dt)

    data = await state.get_data()
    summary = build_brief_summary(data)
    await state.set_state(BriefStates.bf_confirm)
    await message.answer("Супер! Вот что получилось:")
    await message.answer(summary, reply_markup=get_brief_confirm_menu())


@user_router.callback_query(F.data == "brief_confirm")
async def brief_confirm(query: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data.get("timestamp_dt"):
        timestamp_dt = datetime.now().astimezone()
        timestamp = timestamp_dt.strftime("%d.%m.%Y %H:%M %Z")
        await state.update_data(timestamp=timestamp, timestamp_dt=timestamp_dt)
        data = await state.get_data()

    summary = build_brief_summary(data)
    await save_brief_to_db(data)

    admin_id = admin_chat_id()
    if admin_id:
        try:
            from .app import bot

            await bot.send_message(
                admin_id,
                f"New brief:\n{data.get('timestamp')}\n{summary}",
            )
        except Exception:
            import logging

            logging.getLogger(__name__).exception("Failed to forward brief to admin")

    await state.clear()
    if query.message:
        await query.message.answer("Бриф сохранен! Уже готовлюсь предложить решение.", reply_markup=ReplyKeyboardRemove())
        await query.message.answer(
            "Хотите что-то еще?",
            reply_markup=get_branch_menu(show_admin_panel=is_admin_message(query.message)),
        )
    await query.answer()


@user_router.callback_query(F.data == "brief_edit")
async def brief_edit(query: CallbackQuery, state: FSMContext):
    if query.message:
        await query.message.answer("Что хотите изменить?", reply_markup=get_brief_edit_menu())
    await query.answer()


@user_router.callback_query(F.data == "edit_back")
async def brief_edit_back(query: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    summary = build_brief_summary(data)
    await state.set_state(BriefStates.bf_confirm)
    if query.message:
        await query.message.answer("Текущая версия:")
        await query.message.answer(summary, reply_markup=get_brief_confirm_menu())
    await query.answer()


@user_router.callback_query(F.data.in_({"edit_name", "edit_contact", "edit_description"}))
async def brief_edit_field(query: CallbackQuery, state: FSMContext):
    field_map = {
        "edit_name": ("name", "имя"),
        "edit_contact": ("contact", "контакт"),
        "edit_description": ("description", "описание"),
    }
    field_key, field_label = field_map[query.data]
    await state.update_data(edit_field=field_key, edit_label=field_label)
    await state.set_state(BriefStates.bf_edit_value)
    if query.message:
        await query.message.answer(f"Введите новое значение для: {field_label}")
    await query.answer()


@user_router.message(BriefStates.bf_edit_value)
async def brief_edit_value(message: Message, state: FSMContext):
    data = await state.get_data()
    field_key = data.get("edit_field")
    if field_key:
        await state.update_data({field_key: message.text})
        await state.update_data(edit_field=None, edit_label=None)

    data = await state.get_data()
    summary = build_brief_summary(data)
    await state.set_state(BriefStates.bf_confirm)
    await message.answer("Готово! Вот обновленная версия:")
    await message.answer(summary, reply_markup=get_brief_confirm_menu())


@user_router.callback_query(F.data == "brief_cancel")
async def brief_cancel(query: CallbackQuery, state: FSMContext):
    await state.clear()
    if query.message:
        await query.message.answer("Бриф отменен. Если захотите — можем вернуться к нему в любой момент.", reply_markup=ReplyKeyboardRemove())
        await query.message.answer(
            "Чем могу помочь дальше?",
            reply_markup=get_branch_menu(show_admin_panel=is_admin_message(query.message)),
        )
    await query.answer()


@user_router.message(F.text & ~F.text.startswith("/"))
async def unknown_message(message: Message):
    await message.answer(
        "Извините, я не понял. Нажмите /start, и я помогу.",
        reply_markup=get_back_menu(),
    )
