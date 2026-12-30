"""The front door: receives messages and decides who answers."""
import csv
import io
import os
import secrets
from pathlib import Path

import ollama
from dotenv import load_dotenv
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field

import db
import leads
from notify import send_alert

HERE = Path(__file__).parent
os.chdir(HERE)                 # so files are found wherever you start it from
load_dotenv(HERE / ".env")
db.setup()

app = FastAPI(title="Software Tech AI Front Desk")
login = HTTPBasic()

RULES = """You are the website assistant of Software Tech.
Rules:
- Answer in 1 to 3 short sentences.
- Use only the facts below. If something is not there, say the team will confirm it.
- Never invent prices, dates, tools or technical plans.
- When the visitor is interested, offer the free 30-minute consultation.

FACTS:
"""


class Message(BaseModel):
    message: str = Field(min_length=1, max_length=600)
    session: str = Field(min_length=8, max_length=64)


class Status(BaseModel):
    status: str = Field(pattern="^(New|Contacted|Closed)$")


def ask_ai(session, question):
    """Send the facts, the recent chat (memory) and the new question to the AI."""
    info = (HERE / "info.txt").read_text(encoding="utf-8")
    messages = [{"role": "system", "content": RULES + info},
                *db.history(session),
                {"role": "user", "content": question}]
    try:
        reply = ollama.chat(model=os.getenv("MODEL", "llama3.2:3b"), messages=messages,
                            options={"temperature": 0.2, "num_ctx": 4096})
        return reply["message"]["content"].strip()
    except Exception as error:
        print("AI error:", error)
        return ("I can't answer that right now. Type 'talk to a human' "
                "and our team will contact you.")


@app.post("/chat")
def chat(msg: Message, tasks: BackgroundTasks):
    state = db.get_state(msg.session)
    reply, state, finished = leads.handle(msg.message, state)

    if reply is None:                      # a normal question: the AI answers
        reply = ask_ai(msg.session, msg.message)
        if state.get("lead") is not None:  # then return to the form
            reply += "\n\n" + leads.ask(state["lead"])
        else:                              # remember if we offered a call
            state["offered"] = "consultation" in reply.lower()

    db.set_state(msg.session, state)
    db.add_message(msg.session, "user", msg.message)
    db.add_message(msg.session, "assistant", reply)

    if finished:
        db.add_lead(finished)
        tasks.add_task(send_alert, finished)   # alert without slowing the chat
    return {"answer": reply}


# ---------- pages ----------
@app.get("/")
def home():
    return FileResponse(HERE / "index.html")


@app.get("/widget.js")
def widget():
    return FileResponse(HERE / "widget.js")


# ---------- private dashboard ----------
def admin_only(user: HTTPBasicCredentials = Depends(login)):
    password = os.getenv("ADMIN_PASSWORD", "")
    ok = (password
          and secrets.compare_digest(user.username.encode(), b"admin")
          and secrets.compare_digest(user.password.encode(), password.encode()))
    if not ok:
        raise HTTPException(401, "Wrong login", {"WWW-Authenticate": "Basic"})


@app.get("/admin", dependencies=[Depends(admin_only)])
def admin():
    return FileResponse(HERE / "admin.html")


@app.get("/api/leads", dependencies=[Depends(admin_only)])
def list_leads():
    return db.all_leads()


@app.post("/api/leads/{lead_id}", dependencies=[Depends(admin_only)])
def update_lead(lead_id: int, body: Status):
    db.set_status(lead_id, body.status)
    return {"ok": True}


@app.get("/api/export", dependencies=[Depends(admin_only)])
def export():
    """Download all leads as a file that opens in Excel."""
    out = io.StringIO()
    writer = csv.writer(out)
    columns = ["id", "created", "name", "contact", "need", "time", "status"]
    writer.writerow(columns)
    for lead in db.all_leads():
        row = [str(lead[c]) for c in columns]
        # stop Excel from running typed text as a formula
        writer.writerow(["'" + v if v[:1] in "=+-@" else v for v in row])
    return Response("\ufeff" + out.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=leads.csv"})
