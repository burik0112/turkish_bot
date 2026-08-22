import asyncpg
from config import DATABASE_URL

_pool = None

async def get_pool():
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
    return _pool

async def init_db():
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                phone TEXT,
                level TEXT DEFAULT 'A1',
                score INTEGER DEFAULT 0,
                is_admin BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS vocabulary (
                id SERIAL PRIMARY KEY,
                word TEXT NOT NULL,
                translation TEXT NOT NULL,
                example TEXT,
                level TEXT DEFAULT 'A1',
                category TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS grammar (
                id SERIAL PRIMARY KEY,
                rule_name TEXT NOT NULL,
                explanation TEXT NOT NULL,
                examples TEXT,
                level TEXT DEFAULT 'A1'
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id SERIAL PRIMARY KEY,
                question TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                level TEXT DEFAULT 'A1',
                category TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                message TEXT,
                bot_reply TEXT,
                score INTEGER,
                timestamp TIMESTAMP DEFAULT NOW()
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS exam_results (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                exam_type TEXT,
                total_questions INTEGER,
                correct_answers INTEGER,
                score INTEGER,
                taken_at TIMESTAMP DEFAULT NOW()
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS speaking_topics (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                level TEXT DEFAULT 'A1',
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS speaking_responses (
                id SERIAL PRIMARY KEY,
                user_id BIGINT,
                topic_id INTEGER,
                user_answer TEXT NOT NULL,
                ai_score INTEGER,
                ai_feedback TEXT,
                grammar_score INTEGER,
                vocabulary_score INTEGER,
                naturalness_score INTEGER,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

async def add_user(user_id, username, full_name, is_admin=False, phone=None):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO users (user_id, username, full_name, is_admin, phone) VALUES ($1, $2, $3, $4, $5) ON CONFLICT (user_id) DO NOTHING",
            user_id, username, full_name, is_admin, phone
        )

async def get_user(user_id):
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow("SELECT * FROM users WHERE user_id = $1", user_id)
        return dict(row) if row else None

async def update_user_score(user_id, score):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute("UPDATE users SET score = score + $1 WHERE user_id = $2", score, user_id)

async def update_user_level(user_id, level):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute("UPDATE users SET level = $1 WHERE user_id = $2", level, user_id)

async def get_all_users():
    pool = await get_pool()
    async with pool.acquire() as db:
        rows = await db.fetch("SELECT * FROM users")
        return [dict(row) for row in rows]

async def get_questions_by_level(level, limit=10):
    pool = await get_pool()
    async with pool.acquire() as db:
        rows = await db.fetch(
            "SELECT * FROM questions WHERE level = $1 ORDER BY RANDOM() LIMIT $2",
            level, limit
        )
        return [dict(row) for row in rows]

async def get_word_by_category(category):
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow(
            "SELECT * FROM vocabulary WHERE category = $1 ORDER BY RANDOM() LIMIT 1",
            category
        )
        return dict(row) if row else None

async def get_grammar_by_level(level):
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow(
            "SELECT * FROM grammar WHERE level = $1 ORDER BY RANDOM() LIMIT 1",
            level
        )
        return dict(row) if row else None

async def add_chat_history(user_id, message, bot_reply, score):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO chat_history (user_id, message, bot_reply, score) VALUES ($1, $2, $3, $4)",
            user_id, message, bot_reply, score
        )

async def save_exam_result(user_id, exam_type, total, correct, score):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO exam_results (user_id, exam_type, total_questions, correct_answers, score) VALUES ($1, $2, $3, $4, $5)",
            user_id, exam_type, total, correct, score
        )

async def get_user_stats(user_id):
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow(
            "SELECT COUNT(*) as total_exams, AVG(score) as avg_score FROM exam_results WHERE user_id = $1",
            user_id
        )
        return dict(row) if row else None

async def get_total_users():
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow("SELECT COUNT(*) FROM users")
        return row[0]

async def add_vocabulary(word, translation, example, level, category):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO vocabulary (word, translation, example, level, category) VALUES ($1, $2, $3, $4, $5)",
            word, translation, example, level, category
        )

async def add_grammar_rule(rule_name, explanation, examples, level):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO grammar (rule_name, explanation, examples, level) VALUES ($1, $2, $3, $4)",
            rule_name, explanation, examples, level
        )

async def add_question(question, option_a, option_b, option_c, option_d, correct_answer, level, category):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO questions (question, option_a, option_b, option_c, option_d, correct_answer, level, category) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)",
            question, option_a, option_b, option_c, option_d, correct_answer, level, category
        )

async def add_speaking_topic(title, description, level):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            "INSERT INTO speaking_topics (title, description, level) VALUES ($1, $2, $3)",
            title, description, level
        )

async def get_active_speaking_topics():
    pool = await get_pool()
    async with pool.acquire() as db:
        rows = await db.fetch(
            "SELECT * FROM speaking_topics WHERE is_active = TRUE ORDER BY created_at DESC"
        )
        return [dict(row) for row in rows]

async def get_speaking_topic_by_id(topic_id):
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow("SELECT * FROM speaking_topics WHERE id = $1", topic_id)
        return dict(row) if row else None

async def save_speaking_response(user_id, topic_id, user_answer, ai_score, ai_feedback, grammar_score, vocabulary_score, naturalness_score):
    pool = await get_pool()
    async with pool.acquire() as db:
        await db.execute(
            """INSERT INTO speaking_responses 
            (user_id, topic_id, user_answer, ai_score, ai_feedback, grammar_score, vocabulary_score, naturalness_score) 
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)""",
            user_id, topic_id, user_answer, ai_score, ai_feedback, grammar_score, vocabulary_score, naturalness_score
        )

async def get_speaking_responses_by_user(user_id):
    pool = await get_pool()
    async with pool.acquire() as db:
        rows = await db.fetch(
            """SELECT sr.*, st.title as topic_title 
            FROM speaking_responses sr 
            JOIN speaking_topics st ON sr.topic_id = st.id 
            WHERE sr.user_id = $1 
            ORDER BY sr.created_at DESC""",
            user_id
        )
        return [dict(row) for row in rows]

async def get_all_speaking_responses():
    pool = await get_pool()
    async with pool.acquire() as db:
        rows = await db.fetch(
            """SELECT sr.*, u.full_name, u.phone, st.title as topic_title 
            FROM speaking_responses sr 
            JOIN users u ON sr.user_id = u.user_id 
            JOIN speaking_topics st ON sr.topic_id = st.id 
            ORDER BY sr.created_at DESC"""
        )
        return [dict(row) for row in rows]

async def get_user_speaking_stats(user_id):
    pool = await get_pool()
    async with pool.acquire() as db:
        row = await db.fetchrow(
            """SELECT COUNT(*) as total, AVG(ai_score) as avg_score 
            FROM speaking_responses WHERE user_id = $1""",
            user_id
        )
        return dict(row) if row else None
