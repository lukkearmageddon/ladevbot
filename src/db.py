import logging
import hashlib

import asyncpg

from .config import config
from .utils import encrypt_text, encryption_enabled

logger = logging.getLogger(__name__)

_db_pool: asyncpg.Pool | None = None


async def init_db() -> asyncpg.Pool | None:
    global _db_pool
    if not config.DATABASE_URL:
        logger.error("DATABASE_URL environment variable is not set; DB storage disabled")
        _db_pool = None
        return None
    dsn = config.DATABASE_URL.get_secret_value()
    _db_pool = await asyncpg.create_pool(dsn=dsn)
    async with _db_pool.acquire() as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS briefs (
                id BIGSERIAL PRIMARY KEY,
                timestamp TIMESTAMPTZ NOT NULL,
                user_id BIGINT,
                username TEXT,
                name TEXT,
                contact TEXT,
                contact_hash TEXT,
                description TEXT
            )
            """
        )
        await conn.execute(
            """
            ALTER TABLE briefs
            ADD COLUMN IF NOT EXISTS contact_hash TEXT
            """
        )
        await conn.execute(
            """
            CREATE INDEX IF NOT EXISTS briefs_contact_hash_idx
            ON briefs (contact_hash)
            """
        )
    return _db_pool


async def close_db() -> None:
    global _db_pool
    if _db_pool is not None:
        await _db_pool.close()
        _db_pool = None


def has_db() -> bool:
    return _db_pool is not None


async def save_brief_to_db(data: dict) -> None:
	if _db_pool is None:
		logger.error("DB pool is not initialized; cannot save brief")
		return
	try:
		raw_contact = data.get("contact")
		contact = encrypt_text(raw_contact)
		contact_hash = None
		if raw_contact:
			contact_hash = hashlib.sha256(raw_contact.strip().lower().encode("utf-8")).hexdigest()
		description = encrypt_text(data.get("description"))
		await _db_pool.execute(
			"""
			INSERT INTO briefs (timestamp, user_id, username, name, contact, contact_hash, description)
			VALUES ($1, $2, $3, $4, $5, $6, $7)
			""",
			data.get("timestamp_dt"),
			data.get("user_id"),
			data.get("username"),
			data.get("name"),
			contact,
			contact_hash,
			description,
		)
	except Exception:
		logger.exception("Failed to save brief to DB")


async def fetch_brief_by_id(brief_id: int) -> asyncpg.Record | None:
    if _db_pool is None:
        return None
    query = """
        SELECT id, timestamp, user_id, username, name, contact, description
        FROM briefs
        WHERE id = $1
    """
    return await _db_pool.fetchrow(query, brief_id)


async def count_briefs() -> int:
    if _db_pool is None:
        return 0
    query = "SELECT COUNT(*) FROM briefs"
    return await _db_pool.fetchval(query)


async def fetch_briefs_page(limit: int, offset: int) -> list[asyncpg.Record]:
    if _db_pool is None:
        return []
    query = """
        SELECT id, timestamp, username, name, contact
        FROM briefs
        ORDER BY id DESC
        LIMIT $1 OFFSET $2
    """
    return await _db_pool.fetch(query, limit, offset)


async def count_search(term: str) -> int:
	if _db_pool is None:
		return 0
	if encryption_enabled():
		query = """
			SELECT COUNT(*)
			FROM briefs
			WHERE name ILIKE $1 OR username ILIKE $1 OR contact_hash = $2
		"""
		contact_hash = hashlib.sha256(term.strip().lower().encode("utf-8")).hexdigest()
		return await _db_pool.fetchval(query, f"%{term}%", contact_hash)
	query = """
		SELECT COUNT(*)
		FROM briefs
		WHERE
			name ILIKE $1 OR
			contact ILIKE $1 OR
			description ILIKE $1 OR
			username ILIKE $1
	"""
	return await _db_pool.fetchval(query, f"%{term}%")


async def fetch_search_page(term: str, limit: int, offset: int) -> list[asyncpg.Record]:
	if _db_pool is None:
		return []
	if encryption_enabled():
		query = """
			SELECT id, timestamp, username, name, contact
			FROM briefs
			WHERE name ILIKE $1 OR username ILIKE $1 OR contact_hash = $2
			ORDER BY id DESC
			LIMIT $3 OFFSET $4
		"""
		contact_hash = hashlib.sha256(term.strip().lower().encode("utf-8")).hexdigest()
		return await _db_pool.fetch(query, f"%{term}%", contact_hash, limit, offset)
	query = """
		SELECT id, timestamp, username, name, contact
		FROM briefs
		WHERE
			name ILIKE $1 OR
			contact ILIKE $1 OR
			description ILIKE $1 OR
			username ILIKE $1
		ORDER BY id DESC
		LIMIT $2 OFFSET $3
	"""
	return await _db_pool.fetch(query, f"%{term}%", limit, offset)


async def clear_briefs() -> None:
	if _db_pool is None:
		return
	await _db_pool.execute("TRUNCATE TABLE briefs RESTART IDENTITY")
