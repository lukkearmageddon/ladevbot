from __future__ import annotations

import logging

from aiogram.types import Message
from cryptography.fernet import Fernet, InvalidToken

from .config import config


def build_brief_summary(data: dict) -> str:
    return (
        f"Brief received:\nName: {data.get('name')}\nContact: {data.get('contact')}\n"
        f"Description: {data.get('description')}"
    )


def _parse_admin_id(value) -> int | None:
    if not value:
        return None
    try:
        return int(value.get_secret_value())
    except ValueError:
        return None


ADMIN_CHAT_ID = _parse_admin_id(config.ADMIN_CHAT_ID)
ADMIN_USER_ID = _parse_admin_id(config.ADMIN_USER_ID)
_FERNET: Fernet | None = None
logger = logging.getLogger(__name__)

if config.ENCRYPTION_KEY:
    try:
        _FERNET = Fernet(config.ENCRYPTION_KEY.get_secret_value())
    except Exception:
        logger.exception("Invalid ENCRYPTION_KEY; encryption disabled")


def is_admin_user(user_id: int | None, chat_id: int | None = None) -> bool:
    if user_id is None and chat_id is None:
        return False
    if ADMIN_USER_ID is not None and user_id == ADMIN_USER_ID:
        return True
    if ADMIN_CHAT_ID is not None and chat_id == ADMIN_CHAT_ID:
        return True
    return False


def admin_chat_id() -> int | None:
    return ADMIN_CHAT_ID


def format_briefs_list(records: list, title: str) -> str:
	if not records:
		return f"{title}\nNo briefs found."
	lines = [title]
	for r in records:
		contact = decrypt_optional(r["contact"]) if "contact" in r else None
		ts = r["timestamp"].astimezone().strftime("%d.%m.%Y %H:%M %Z")
		lines.append(
			f"#{r['id']} | {ts} | {r['name'] or '-'} | {contact or '-'} | @{r['username'] or '-'}"
		)
	return "\n".join(lines)


def is_admin_message(message: Message | None) -> bool:
	if not message:
		return False
	user_id = message.from_user.id if message.from_user else None
	chat_id = message.chat.id if message.chat else None
	return is_admin_user(user_id, chat_id)


def encryption_enabled() -> bool:
	return _FERNET is not None


def encrypt_text(value: str | None) -> str | None:
	if value is None:
		return None
	if _FERNET is None:
		return value
	return _FERNET.encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_optional(value: str | None) -> str | None:
	if value is None:
		return None
	if _FERNET is None:
		return value
	try:
		return _FERNET.decrypt(value.encode("utf-8")).decode("utf-8")
	except InvalidToken:
		logger.error("Failed to decrypt value; returning raw")
		return value
