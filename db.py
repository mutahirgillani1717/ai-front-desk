"""The filing cabinet: saves chats and leads in a small database file."""
import json
import sqlite3
from contextlib import closing

DB_FILE = "frontdesk.db"


def run(sql, args=()):
    """Run one database command and give back any rows."""
    with closing(sqlite3.connect(DB_FILE)) as con:
        con.row_factory = sqlite3.Row
        with con:
            return [dict(row) for row in con.execute(sql, args).fetchall()]


def setup():
    run("""CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY, session TEXT, role TEXT, content TEXT)""")
    run("""CREATE TABLE IF NOT EXISTS sessions(
        session TEXT PRIMARY KEY, state TEXT)""")
    run("""CREATE TABLE IF NOT EXISTS leads(
        id INTEGER PRIMARY KEY, created TEXT DEFAULT (datetime('now','localtime')),
        name TEXT, contact TEXT, need TEXT, time TEXT, status TEXT DEFAULT 'New')""")


# ---- chat memory ----
def add_message(session, role, content):
    run("INSERT INTO messages(session, role, content) VALUES(?,?,?)",
        (session, role, content))


def history(session, limit=8):
    """The last few messages, oldest first."""
    rows = run("SELECT role, content FROM messages WHERE session=? "
               "ORDER BY id DESC LIMIT ?", (session, limit))
    return rows[::-1]


# ---- where each visitor is in the booking questions ----
def get_state(session):
    rows = run("SELECT state FROM sessions WHERE session=?", (session,))
    return json.loads(rows[0]["state"]) if rows else {}


def set_state(session, state):
    run("INSERT OR REPLACE INTO sessions VALUES(?,?)", (session, json.dumps(state)))


# ---- leads ----
def add_lead(lead):
    run("INSERT INTO leads(name, contact, need, time) VALUES(?,?,?,?)",
        (lead["name"], lead["contact"], lead["need"], lead["time"]))


def all_leads():
    return run("SELECT * FROM leads ORDER BY id DESC")


def set_status(lead_id, status):
    run("UPDATE leads SET status=? WHERE id=?", (status, lead_id))
