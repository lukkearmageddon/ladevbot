from aiogram.fsm.state import State, StatesGroup


class BriefStates(StatesGroup):
    bf_name = State()
    bf_contact = State()
    bf_description = State()
    bf_confirm = State()
    bf_edit_value = State()


class AdminStates(StatesGroup):
	search_term = State()
