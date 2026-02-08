# ladevbot — Telegram bot for briefs

The bot helps sell services and collect project briefs. It supports:
- Services menu (TG-bots, websites, sales automation)
- Brief flow with edit/confirm step
- Admin panel with pagination, search, and DB clear
- PostgreSQL storage with optional field encryption (Fernet)

## Project Structure

- `main.py` — entry point
- `src/app.py` — bot startup, routers, logging
- `src/handlers_user.py` — user flow
- `src/handlers_admin.py` — admin panel
- `src/db.py` — PostgreSQL access
- `src/keyboards.py` — keyboards
- `src/states.py` — FSM states
- `src/utils.py` — helpers, admin checks, encryption
- `data/` — logs

## Requirements

- Python 3.11+
- PostgreSQL

## Environment Variables

Create `.env` in project root:

```
BOT_TOKEN=...
ADMIN_USER_ID=123456789
ADMIN_CHAT_ID=123456789
DATABASE_URL=postgresql://user:password@host:5432/dbname
ENCRYPTION_KEY=...   # optional, Fernet key
```

Generate Fernet key:

```bash
python - <<'PY'
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
PY
```

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Admin Panel

- `/admin` — opens admin panel (admin only)
- Briefs list with pagination
- Search by name/username, and exact contact match if encrypted
- Clear database with confirmation

## Security Notes

- `contact` and `description` are encrypted if `ENCRYPTION_KEY` is set.
- Search is limited to name/username and exact contact match when encryption is enabled.
- Access is restricted by `ADMIN_USER_ID`.
