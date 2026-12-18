from contextlib import asynccontextmanager
from datetime import date, timedelta
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .db import db, one, rows

TITLE = "Orbit API"


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(title=TITLE, version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


def require(item):
    if item is None:
        raise HTTPException(404, "Record not found")
    return item


def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS goals(id INTEGER PRIMARY KEY, subject TEXT UNIQUE NOT NULL, weekly_minutes INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, subject TEXT NOT NULL, minutes INTEGER NOT NULL, day TEXT NOT NULL, note TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS meta(seed INTEGER PRIMARY KEY);
        """)
        if not one(c, "SELECT seed FROM meta"):
            c.executemany(
                "INSERT INTO goals(subject,weekly_minutes) VALUES (?,?)",
                [("German", 300), ("Python", 180), ("Medical reading", 120)],
            )
            c.executemany(
                "INSERT INTO sessions(subject,minutes,day,note) VALUES (?,?,?,?)",
                [
                    (
                        "German",
                        45,
                        str(date.today() - timedelta(days=3)),
                        "Listening practice",
                    ),
                    (
                        "Python",
                        60,
                        str(date.today() - timedelta(days=2)),
                        "FastAPI models",
                    ),
                    ("German", 30, str(date.today() - timedelta(days=1)), "Vocabulary"),
                    ("Medical reading", 35, str(date.today()), "Clinical cases"),
                ],
            )
            c.execute("INSERT INTO meta VALUES(1)")


class Goal(BaseModel):
    subject: str = Field(min_length=1, max_length=70)
    weekly_minutes: int = Field(ge=15, le=10080)


class Session(BaseModel):
    subject: str = Field(min_length=1, max_length=70)
    minutes: int = Field(ge=1, le=1440)
    day: date
    note: str = Field(default="", max_length=250)


@app.get("/api/dashboard")
def dashboard():
    now = date.today()
    days = [str(now - timedelta(days=i)) for i in range(6, -1, -1)]
    with db() as c:
        sessions = rows(c, "SELECT * FROM sessions ORDER BY day DESC,id DESC")
        goals = rows(c, "SELECT * FROM goals ORDER BY id")
    week = [x for x in sessions if days[0] <= x["day"] <= days[-1]]
    activity = [
        {"day": d, "minutes": sum(s["minutes"] for s in week if s["day"] == d)}
        for d in days
    ]
    for g in goals:
        g["completed"] = sum(x["minutes"] for x in week if x["subject"] == g["subject"])
    active = {x["day"] for x in sessions if x["day"] <= str(now)}
    cursor = now if str(now) in active else now - timedelta(days=1)
    streak = 0
    while str(cursor) in active:
        streak += 1
        cursor -= timedelta(days=1)
    return {
        "goals": goals,
        "sessions": sessions,
        "activity": activity,
        "week_minutes": sum(x["minutes"] for x in week),
        "week_sessions": len(week),
        "streak": streak,
    }


@app.post("/api/goals", status_code=201)
def add_goal(goal: Goal):
    with db() as c:
        if one(
            c,
            "SELECT id FROM goals WHERE lower(subject)=lower(?)",
            (goal.subject.strip(),),
        ):
            raise HTTPException(409, "Subject already exists")
        if not goal.subject.strip():
            raise HTTPException(422, "Subject is required")
        cur = c.execute(
            "INSERT INTO goals(subject,weekly_minutes) VALUES (?,?)",
            (goal.subject.strip(), goal.weekly_minutes),
        )
        return {"id": cur.lastrowid}


@app.post("/api/sessions", status_code=201)
def add_session(session: Session):
    if session.day > date.today():
        raise HTTPException(422, "Session date cannot be in the future")
    with db() as c:
        require(one(c, "SELECT id FROM goals WHERE subject=?", (session.subject,)))
        cur = c.execute(
            "INSERT INTO sessions(subject,minutes,day,note) VALUES (?,?,?,?)",
            (session.subject, session.minutes, str(session.day), session.note),
        )
        return {"id": cur.lastrowid}


@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: int):
    with db() as c:
        require(one(c, "SELECT id FROM sessions WHERE id=?", (session_id,)))
        c.execute("DELETE FROM sessions WHERE id=?", (session_id,))
    return {"ok": True}


# Serve the compiled SPA when available; API routes remain higher priority.
DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
