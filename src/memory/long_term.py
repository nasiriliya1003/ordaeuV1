
"""
Tier 3 - Long-Term Memory
SQLite for structured user data + ChromaDB for semantic search.
Importance-gated: only persists interactions scoring >= threshold.
"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path


class LongTermMemory:
    def __init__(self, db_path: str, chroma_path: str, importance_threshold: float = 0.7):
        self.threshold = importance_threshold
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        self._collection = None
        self._init_chroma(chroma_path)

    def _init_schema(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id     TEXT PRIMARY KEY,
                first_name  TEXT, last_name   TEXT,
                age         INTEGER, income   REAL,
                expenses    REAL,    debt     REAL,
                goals       TEXT,    preferences TEXT,
                created_at  TEXT,    updated_at  TEXT
            );
            CREATE TABLE IF NOT EXISTS interactions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    TEXT, data_type TEXT,
                content    TEXT, importance REAL,
                created_at TEXT
            );
        """)
        self.conn.commit()

    def _init_chroma(self, path: str):
        try:
            import chromadb
            client = chromadb.PersistentClient(path=path)
            self._collection = client.get_or_create_collection(
                name="financial_docs",
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as e:
            print(f"⚠️  ChromaDB unavailable: {e}")

    # ── Write ──────────────────────────────────────────────────────────

    def store(self, data_type: str, payload: dict, importance: float) -> bool:
        """Persist only if importance >= threshold. Returns whether persisted."""
        if importance < self.threshold:
            return False
        now = datetime.now().isoformat()
        if data_type == "profile":
            self._upsert_user(payload, now)
        else:
            self.conn.execute(
                "INSERT INTO interactions (user_id, data_type, content, importance, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (payload.get("user_id", "unknown"), data_type,
                 json.dumps(payload), importance, now)
            )
            self.conn.commit()
        return True

    def _upsert_user(self, profile: dict, now: str):
        uid = profile.get("user_id", "")
        existing = self.get_profile(uid)
        goals = json.dumps(profile.get("goals", []))
        prefs = json.dumps(profile.get("preferences", {}))
        if existing:
            self.conn.execute(
                "UPDATE users SET first_name=?, last_name=?, age=?, income=?, "
                "expenses=?, debt=?, goals=?, preferences=?, updated_at=? WHERE user_id=?",
                (profile.get("first_name"), profile.get("last_name"),
                 profile.get("age"), profile.get("income"),
                 profile.get("expenses"), profile.get("debt"),
                 goals, prefs, now, uid)
            )
        else:
            self.conn.execute(
                "INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (uid, profile.get("first_name"), profile.get("last_name"),
                 profile.get("age"), profile.get("income"),
                 profile.get("expenses"), profile.get("debt"),
                 goals, prefs, now, now)
            )
        self.conn.commit()

    # ── Read ───────────────────────────────────────────────────────────

    def get_profile(self, user_id: str) -> dict | None:
        row = self.conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        if not row:
            return None
        data = dict(row)
        for field in ("goals", "preferences"):
            if data.get(field):
                try: data[field] = json.loads(data[field])
                except Exception: pass
        return data

    def get_interactions(self, user_id: str, limit=10) -> list:
        rows = self.conn.execute(
            "SELECT * FROM interactions WHERE user_id=? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        ).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            try: d["content"] = json.loads(d["content"])
            except Exception: pass
            result.append(d)
        return result

    def search_documents(self, query: str, n=3) -> list:
        if not self._collection:
            return []
        try:
            res = self._collection.query(query_texts=[query], n_results=n)
            return res["documents"][0] if res.get("documents") else []
        except Exception:
            return []
