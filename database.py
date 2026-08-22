import aiosqlite
from config import DB_PATH

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                phone TEXT,
                level TEXT DEFAULT 'A1',
                score INTEGER DEFAULT 0,
                is_admin BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS vocabulary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                translation TEXT NOT NULL,
                example TEXT,
                level TEXT DEFAULT 'A1',
                category TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS grammar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_name TEXT NOT NULL,
                explanation TEXT NOT NULL,
                examples TEXT,
                level TEXT DEFAULT 'A1'
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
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
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message TEXT,
                bot_reply TEXT,
                score INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS exam_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                exam_type TEXT,
                total_questions INTEGER,
                correct_answers INTEGER,
                score INTEGER,
                taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS speaking_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                level TEXT DEFAULT 'A1',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS speaking_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                topic_id INTEGER,
                user_answer TEXT NOT NULL,
                ai_score INTEGER,
                ai_feedback TEXT,
                grammar_score INTEGER,
                vocabulary_score INTEGER,
                naturalness_score INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_user(user_id, username, full_name, is_admin=False, phone=None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, full_name, is_admin, phone) VALUES (?, ?, ?, ?, ?)",
            (user_id, username, full_name, is_admin, phone)
        )
        await db.commit()

async def get_user(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def update_user_score(user_id, score):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET score = score + ? WHERE user_id = ?", (score, user_id))
        await db.commit()

async def update_user_level(user_id, level):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET level = ? WHERE user_id = ?", (level, user_id))
        await db.commit()

async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users") as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def get_questions_by_level(level, limit=10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM questions WHERE level = ? ORDER BY RANDOM() LIMIT ?",
            (level, limit)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def get_word_by_category(category):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM vocabulary WHERE category = ? ORDER BY RANDOM() LIMIT 1",
            (category,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def get_grammar_by_level(level):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM grammar WHERE level = ? ORDER BY RANDOM() LIMIT 1",
            (level,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def add_chat_history(user_id, message, bot_reply, score):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO chat_history (user_id, message, bot_reply, score) VALUES (?, ?, ?, ?)",
            (user_id, message, bot_reply, score)
        )
        await db.commit()

async def save_exam_result(user_id, exam_type, total, correct, score):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO exam_results (user_id, exam_type, total_questions, correct_answers, score) VALUES (?, ?, ?, ?, ?)",
            (user_id, exam_type, total, correct, score)
        )
        await db.commit()

async def get_user_stats(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT COUNT(*) as total_exams, AVG(score) as avg_score FROM exam_results WHERE user_id = ?",
            (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def get_total_users():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            row = await cursor.fetchone()
            return row[0]

async def add_vocabulary(word, translation, example, level, category):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO vocabulary (word, translation, example, level, category) VALUES (?, ?, ?, ?, ?)",
            (word, translation, example, level, category)
        )
        await db.commit()

async def add_grammar_rule(rule_name, explanation, examples, level):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO grammar (rule_name, explanation, examples, level) VALUES (?, ?, ?, ?)",
            (rule_name, explanation, examples, level)
        )
        await db.commit()

async def add_question(question, option_a, option_b, option_c, option_d, correct_answer, level, category):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO questions (question, option_a, option_b, option_c, option_d, correct_answer, level, category) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (question, option_a, option_b, option_c, option_d, correct_answer, level, category)
        )
        await db.commit()

async def add_speaking_topic(title, description, level):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO speaking_topics (title, description, level) VALUES (?, ?, ?)",
            (title, description, level)
        )
        await db.commit()

async def get_active_speaking_topics():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM speaking_topics WHERE is_active = 1 ORDER BY created_at DESC"
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def get_speaking_topic_by_id(topic_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM speaking_topics WHERE id = ?", (topic_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def save_speaking_response(user_id, topic_id, user_answer, ai_score, ai_feedback, grammar_score, vocabulary_score, naturalness_score):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO speaking_responses 
            (user_id, topic_id, user_answer, ai_score, ai_feedback, grammar_score, vocabulary_score, naturalness_score) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, topic_id, user_answer, ai_score, ai_feedback, grammar_score, vocabulary_score, naturalness_score)
        )
        await db.commit()

async def get_speaking_responses_by_user(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT sr.*, st.title as topic_title 
            FROM speaking_responses sr 
            JOIN speaking_topics st ON sr.topic_id = st.id 
            WHERE sr.user_id = ? 
            ORDER BY sr.created_at DESC""",
            (user_id,)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def get_all_speaking_responses():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT sr.*, u.full_name, u.phone, st.title as topic_title 
            FROM speaking_responses sr 
            JOIN users u ON sr.user_id = u.user_id 
            JOIN speaking_topics st ON sr.topic_id = st.id 
            ORDER BY sr.created_at DESC"""
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def get_user_speaking_stats(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT COUNT(*) as total, AVG(ai_score) as avg_score 
            FROM speaking_responses WHERE user_id = ?""",
            (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None
