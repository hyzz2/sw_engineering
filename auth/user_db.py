"""
사용자 SQLite DB — 회원가입/로그인 + favorites + playlists.
모두 같은 users.db 파일에 저장.
"""
import json
import sqlite3
from pathlib import Path
from typing import Optional

from auth.hash import hash_password, verify_password

_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "users.db"
_DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    with sqlite3.connect(_DB_PATH) as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                email       TEXT UNIQUE NOT NULL,
                password    TEXT NOT NULL,
                nickname    TEXT NOT NULL,
                avatar_url  TEXT DEFAULT '',
                role        TEXT NOT NULL DEFAULT 'user',
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS favorites (
                user_id     INTEGER NOT NULL,
                song_id     TEXT NOT NULL,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, song_id)
            );
            CREATE TABLE IF NOT EXISTS playlists (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER NOT NULL,
                name         TEXT NOT NULL,
                description  TEXT DEFAULT '',
                cover_url    TEXT DEFAULT '',
                emotion      TEXT DEFAULT '',
                is_public    INTEGER NOT NULL DEFAULT 0,
                song_ids     TEXT NOT NULL DEFAULT '[]',
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS follows (
                follower_id  INTEGER NOT NULL,
                followed_id  INTEGER NOT NULL,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (follower_id, followed_id)
            );
            CREATE INDEX IF NOT EXISTS idx_follows_follower  ON follows(follower_id);
            CREATE INDEX IF NOT EXISTS idx_follows_followed  ON follows(followed_id);
            CREATE TABLE IF NOT EXISTS stories (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                song_id     TEXT NOT NULL,
                message     TEXT DEFAULT '',
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_stories_user ON stories(user_id);
            CREATE INDEX IF NOT EXISTS idx_stories_time ON stories(created_at);
            CREATE TABLE IF NOT EXISTS notifications (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER NOT NULL,
                type         TEXT NOT NULL,
                title        TEXT NOT NULL,
                body         TEXT DEFAULT '',
                link         TEXT DEFAULT '',
                is_read      INTEGER NOT NULL DEFAULT 0,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_notif_user ON notifications(user_id, is_read);
            CREATE TABLE IF NOT EXISTS mood_challenge (
                user_id     INTEGER NOT NULL,
                date        TEXT NOT NULL,
                mood        TEXT NOT NULL,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, date)
            );
            CREATE TABLE IF NOT EXISTS playlist_collaborators (
                playlist_id  INTEGER NOT NULL,
                user_id      INTEGER NOT NULL,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (playlist_id, user_id)
            );
            """
        )
        c.commit()


# ── 알림 ──────────────────────────────────────────────────────────────────

def add_notification(user_id: int, ntype: str, title: str, body: str = "", link: str = "") -> None:
    try:
        with sqlite3.connect(_DB_PATH) as c:
            c.execute(
                "INSERT INTO notifications(user_id, type, title, body, link) VALUES(?,?,?,?,?)",
                (user_id, ntype, title, body, link),
            )
            c.commit()
    except Exception:
        pass


def list_notifications(user_id: int, limit: int = 50) -> list[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            "SELECT * FROM notifications WHERE user_id=? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)).fetchall()
    return [dict(r) for r in rows]


def mark_notification_read(user_id: int, notif_id: int) -> None:
    with sqlite3.connect(_DB_PATH) as c:
        c.execute("UPDATE notifications SET is_read=1 WHERE id=? AND user_id=?", (notif_id, user_id))
        c.commit()


def unread_count(user_id: int) -> int:
    with sqlite3.connect(_DB_PATH) as c:
        return c.execute("SELECT COUNT(*) FROM notifications WHERE user_id=? AND is_read=0",
                         (user_id,)).fetchone()[0]


# ── 무드 챌린지 ───────────────────────────────────────────────────────────

def set_today_mood(user_id: int, date_str: str, mood: str) -> dict:
    with sqlite3.connect(_DB_PATH) as c:
        c.execute("""INSERT INTO mood_challenge(user_id, date, mood) VALUES(?,?,?)
                     ON CONFLICT(user_id, date) DO UPDATE SET mood=excluded.mood""",
                  (user_id, date_str, mood))
        c.commit()
    return {"date": date_str, "mood": mood}


def get_today_mood(user_id: int, date_str: str) -> Optional[str]:
    with sqlite3.connect(_DB_PATH) as c:
        row = c.execute("SELECT mood FROM mood_challenge WHERE user_id=? AND date=?",
                        (user_id, date_str)).fetchone()
    return row[0] if row else None


def mood_history(user_id: int, days: int = 30) -> list[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            f"""SELECT date, mood FROM mood_challenge WHERE user_id=?
                AND date >= date('now', '-{int(days)} days')
                ORDER BY date""", (user_id,)).fetchall()
    return [dict(r) for r in rows]


# ── 플레이리스트 협업자 ──────────────────────────────────────────────────

def add_collaborator(playlist_id: int, user_id: int) -> bool:
    try:
        with sqlite3.connect(_DB_PATH) as c:
            c.execute("INSERT OR IGNORE INTO playlist_collaborators VALUES(?,?,CURRENT_TIMESTAMP)",
                      (playlist_id, user_id))
            c.commit()
        return True
    except Exception:
        return False


def list_collaborators(playlist_id: int) -> list[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        try:
            rows = c.execute(
                """SELECT u.id, u.nickname, u.avatar_url FROM playlist_collaborators pc
                   JOIN users u ON u.id = pc.user_id WHERE pc.playlist_id=?""",
                (playlist_id,)).fetchall()
        except sqlite3.OperationalError:
            rows = c.execute(
                """SELECT u.id, u.nickname, '' as avatar_url FROM playlist_collaborators pc
                   JOIN users u ON u.id = pc.user_id WHERE pc.playlist_id=?""",
                (playlist_id,)).fetchall()
    return [dict(r) for r in rows]


def remove_collaborator(playlist_id: int, user_id: int) -> None:
    with sqlite3.connect(_DB_PATH) as c:
        c.execute("DELETE FROM playlist_collaborators WHERE playlist_id=? AND user_id=?",
                  (playlist_id, user_id))
        c.commit()


def is_collaborator(playlist_id: int, user_id: int) -> bool:
    with sqlite3.connect(_DB_PATH) as c:
        row = c.execute("SELECT 1 FROM playlist_collaborators WHERE playlist_id=? AND user_id=?",
                        (playlist_id, user_id)).fetchone()
    return row is not None


# ── 팔로우 ────────────────────────────────────────────────────────────────

def follow(follower_id: int, followed_id: int) -> bool:
    if follower_id == followed_id:
        return False
    try:
        with sqlite3.connect(_DB_PATH) as c:
            cur = c.execute("INSERT OR IGNORE INTO follows(follower_id, followed_id) VALUES(?,?)",
                            (follower_id, followed_id))
            c.commit()
        # 알림: 팔로우받은 사람에게 알림 (신규 row인 경우만)
        if cur.rowcount > 0:
            u = get_user_by_id(follower_id)
            if u:
                add_notification(followed_id, "follow",
                                 f"{u['nickname']}님이 회원님을 팔로우했습니다.", "",
                                 f"/users/{follower_id}")
        return True
    except Exception:
        return False


def unfollow(follower_id: int, followed_id: int) -> bool:
    with sqlite3.connect(_DB_PATH) as c:
        c.execute("DELETE FROM follows WHERE follower_id=? AND followed_id=?",
                  (follower_id, followed_id))
        c.commit()
    return True


def is_following(follower_id: int, followed_id: int) -> bool:
    with sqlite3.connect(_DB_PATH) as c:
        row = c.execute("SELECT 1 FROM follows WHERE follower_id=? AND followed_id=?",
                        (follower_id, followed_id)).fetchone()
    return row is not None


def list_followers(user_id: int) -> list[dict]:
    """user_id를 팔로우하는 사용자 목록."""
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        try:
            rows = c.execute(
                """SELECT u.id, u.email, u.nickname, u.avatar_url
                   FROM follows f JOIN users u ON u.id = f.follower_id
                   WHERE f.followed_id = ?
                   ORDER BY f.created_at DESC""", (user_id,)).fetchall()
        except sqlite3.OperationalError:
            rows = c.execute(
                """SELECT u.id, u.email, u.nickname, '' as avatar_url
                   FROM follows f JOIN users u ON u.id = f.follower_id
                   WHERE f.followed_id = ?
                   ORDER BY f.created_at DESC""", (user_id,)).fetchall()
    return [dict(r) for r in rows]


def list_followings(user_id: int) -> list[dict]:
    """user_id가 팔로우하는 사용자 목록."""
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        try:
            rows = c.execute(
                """SELECT u.id, u.email, u.nickname, u.avatar_url
                   FROM follows f JOIN users u ON u.id = f.followed_id
                   WHERE f.follower_id = ?
                   ORDER BY f.created_at DESC""", (user_id,)).fetchall()
        except sqlite3.OperationalError:
            rows = c.execute(
                """SELECT u.id, u.email, u.nickname, '' as avatar_url
                   FROM follows f JOIN users u ON u.id = f.followed_id
                   WHERE f.follower_id = ?
                   ORDER BY f.created_at DESC""", (user_id,)).fetchall()
    return [dict(r) for r in rows]


def follow_counts(user_id: int) -> dict:
    with sqlite3.connect(_DB_PATH) as c:
        followers = c.execute("SELECT COUNT(*) FROM follows WHERE followed_id=?", (user_id,)).fetchone()[0]
        followings = c.execute("SELECT COUNT(*) FROM follows WHERE follower_id=?", (user_id,)).fetchone()[0]
    return {"followers": followers, "followings": followings}


def search_users(q: str, limit: int = 20) -> list[dict]:
    pat = f"%{q}%"
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        try:
            rows = c.execute(
                """SELECT id, email, nickname, avatar_url FROM users
                   WHERE nickname LIKE ? OR email LIKE ?
                   ORDER BY nickname LIMIT ?""", (pat, pat, limit)).fetchall()
        except sqlite3.OperationalError:
            rows = c.execute(
                """SELECT id, email, nickname, '' as avatar_url FROM users
                   WHERE nickname LIKE ? OR email LIKE ?
                   ORDER BY nickname LIMIT ?""", (pat, pat, limit)).fetchall()
    return [dict(r) for r in rows]


# ── 스토리 (24시간 expire) ─────────────────────────────────────────────────

def create_story(user_id: int, song_id: str, message: str = "") -> dict:
    with sqlite3.connect(_DB_PATH) as c:
        cur = c.execute(
            "INSERT INTO stories(user_id, song_id, message) VALUES(?,?,?)",
            (user_id, song_id, message),
        )
        c.commit()
        sid = cur.lastrowid
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        row = c.execute("SELECT * FROM stories WHERE id=?", (sid,)).fetchone()
    return dict(row)


def feed_stories(user_id: int, hours: int = 24) -> list[dict]:
    """user_id가 팔로우하는 사람의 최근 hours 스토리 + 본인 스토리."""
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        try:
            rows = c.execute(
                f"""SELECT s.id, s.user_id, s.song_id, s.message, s.created_at,
                          u.nickname, u.avatar_url
                   FROM stories s JOIN users u ON u.id = s.user_id
                   WHERE (s.user_id IN
                            (SELECT followed_id FROM follows WHERE follower_id = ?)
                          OR s.user_id = ?)
                     AND s.created_at >= datetime('now', '-{int(hours)} hours')
                   ORDER BY s.created_at DESC""", (user_id, user_id)).fetchall()
        except sqlite3.OperationalError:
            rows = c.execute(
                f"""SELECT s.id, s.user_id, s.song_id, s.message, s.created_at,
                          u.nickname, '' as avatar_url
                   FROM stories s JOIN users u ON u.id = s.user_id
                   WHERE (s.user_id IN
                            (SELECT followed_id FROM follows WHERE follower_id = ?)
                          OR s.user_id = ?)
                     AND s.created_at >= datetime('now', '-{int(hours)} hours')
                   ORDER BY s.created_at DESC""", (user_id, user_id)).fetchall()
    return [dict(r) for r in rows]


# ── 사용자 ────────────────────────────────────────────────────────────────

def create_user(email: str, password: str, nickname: str) -> Optional[dict]:
    try:
        with sqlite3.connect(_DB_PATH) as c:
            cur = c.execute(
                "INSERT INTO users(email, password, nickname) VALUES(?, ?, ?)",
                (email, hash_password(password), nickname),
            )
            c.commit()
            return {"id": cur.lastrowid, "email": email, "nickname": nickname, "role": "user"}
    except sqlite3.IntegrityError:
        return None


def authenticate(email: str, password: str) -> Optional[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        row = c.execute(
            "SELECT id, email, password, nickname, role FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if row is None:
        return None
    if not verify_password(password, row["password"]):
        return None
    return {"id": row["id"], "email": row["email"], "nickname": row["nickname"], "role": row["role"]}


def get_user_by_id(user_id: int) -> Optional[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        # avatar_url 칼럼이 없는 옛 DB 호환
        try:
            row = c.execute(
                "SELECT id, email, nickname, avatar_url, role, created_at FROM users WHERE id = ?", (user_id,)
            ).fetchone()
        except sqlite3.OperationalError:
            c.execute("ALTER TABLE users ADD COLUMN avatar_url TEXT DEFAULT ''")
            row = c.execute(
                "SELECT id, email, nickname, avatar_url, role, created_at FROM users WHERE id = ?", (user_id,)
            ).fetchone()
    return dict(row) if row else None


def update_user(user_id: int, *, nickname: Optional[str] = None,
                password: Optional[str] = None, avatar_url: Optional[str] = None) -> bool:
    sets = []
    vals = []
    if nickname:
        sets.append("nickname = ?"); vals.append(nickname)
    if password:
        sets.append("password = ?"); vals.append(hash_password(password))
    if avatar_url is not None:
        sets.append("avatar_url = ?"); vals.append(avatar_url)
    if not sets:
        return False
    vals.append(user_id)
    with sqlite3.connect(_DB_PATH) as c:
        try:
            c.execute(f"UPDATE users SET {', '.join(sets)} WHERE id = ?", vals)
        except sqlite3.OperationalError:
            c.execute("ALTER TABLE users ADD COLUMN avatar_url TEXT DEFAULT ''")
            c.execute(f"UPDATE users SET {', '.join(sets)} WHERE id = ?", vals)
        c.commit()
    return True


# ── 즐겨찾기 ──────────────────────────────────────────────────────────────

def add_favorite(user_id: int, song_id: str) -> bool:
    try:
        with sqlite3.connect(_DB_PATH) as c:
            c.execute("INSERT OR IGNORE INTO favorites(user_id, song_id) VALUES(?, ?)",
                      (user_id, song_id))
            c.commit()
        return True
    except Exception:
        return False


def remove_favorite(user_id: int, song_id: str) -> bool:
    with sqlite3.connect(_DB_PATH) as c:
        c.execute("DELETE FROM favorites WHERE user_id=? AND song_id=?", (user_id, song_id))
        c.commit()
    return True


def list_favorites(user_id: int) -> list[str]:
    with sqlite3.connect(_DB_PATH) as c:
        rows = c.execute(
            "SELECT song_id FROM favorites WHERE user_id=? ORDER BY created_at DESC", (user_id,)
        ).fetchall()
    return [r[0] for r in rows]


def is_favorite(user_id: int, song_id: str) -> bool:
    with sqlite3.connect(_DB_PATH) as c:
        row = c.execute("SELECT 1 FROM favorites WHERE user_id=? AND song_id=?",
                        (user_id, song_id)).fetchone()
    return row is not None


# ── 플레이리스트 ──────────────────────────────────────────────────────────

def create_playlist(user_id: int, name: str, description: str = "",
                    cover_url: str = "", emotion: str = "", is_public: bool = False) -> dict:
    with sqlite3.connect(_DB_PATH) as c:
        cur = c.execute(
            """INSERT INTO playlists(user_id, name, description, cover_url, emotion, is_public)
               VALUES(?, ?, ?, ?, ?, ?)""",
            (user_id, name, description, cover_url, emotion, 1 if is_public else 0),
        )
        c.commit()
        pid = cur.lastrowid
    return get_playlist(pid)


def get_playlist(pid: int) -> Optional[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        row = c.execute("SELECT * FROM playlists WHERE id=?", (pid,)).fetchone()
    if not row:
        return None
    d = dict(row)
    d["song_ids"] = json.loads(d["song_ids"] or "[]")
    d["is_public"] = bool(d["is_public"])
    return d


def list_playlists(user_id: int) -> list[dict]:
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            "SELECT * FROM playlists WHERE user_id=? ORDER BY created_at DESC", (user_id,)
        ).fetchall()
    out = []
    for row in rows:
        d = dict(row)
        d["song_ids"] = json.loads(d["song_ids"] or "[]")
        d["is_public"] = bool(d["is_public"])
        out.append(d)
    return out


def update_playlist(pid: int, user_id: int, **fields) -> Optional[dict]:
    cur = get_playlist(pid)
    if not cur or cur["user_id"] != user_id:
        return None
    allowed = {"name", "description", "cover_url", "emotion", "is_public", "song_ids"}
    sets = []
    vals = []
    for k, v in fields.items():
        if k not in allowed:
            continue
        if k == "song_ids":
            v = json.dumps(v)
        if k == "is_public":
            v = 1 if v else 0
        sets.append(f"{k}=?")
        vals.append(v)
    if not sets:
        return cur
    vals.append(pid)
    with sqlite3.connect(_DB_PATH) as c:
        c.execute(f"UPDATE playlists SET {', '.join(sets)} WHERE id=?", vals)
        c.commit()
    return get_playlist(pid)


def delete_playlist(pid: int, user_id: int) -> bool:
    with sqlite3.connect(_DB_PATH) as c:
        cur = c.execute("DELETE FROM playlists WHERE id=? AND user_id=?", (pid, user_id))
        c.commit()
    return cur.rowcount > 0


def add_song_to_playlist(pid: int, user_id: int, song_id: str) -> Optional[dict]:
    p = get_playlist(pid)
    if not p or p["user_id"] != user_id:
        return None
    if song_id not in p["song_ids"]:
        p["song_ids"].append(song_id)
        return update_playlist(pid, user_id, song_ids=p["song_ids"])
    return p
