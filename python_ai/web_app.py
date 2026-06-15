from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import smtplib
import sqlite3
import ssl
import uuid
from email.message import EmailMessage
from contextlib import closing
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from fastapi import Body, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    # python-dotenv é opcional; variáveis de ambiente já exportadas funcionam.
    pass

from python_ai.app import calculate_progress_by_subject
from python_ai.insights_ai import generate_insights


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _utc_now_iso() -> str:
    return _utc_now().isoformat().replace("+00:00", "Z")


def _iso_to_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    v = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(v)
    except ValueError:
        return None


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


APP_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(APP_DIR, "local.db")
JWT_SECRET = os.getenv("EDUTRACK_JWT_SECRET", "dev-secret-change-me")
JWT_EXPIRES_HOURS = 24
VALID_STATUSES = {"pending", "in_progress", "completed"}


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Schema idempotente — preserva dados existentes (sem DROP)."""
    os.makedirs(APP_DIR, exist_ok=True)
    with closing(get_conn()) as conn:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                password_reset_token TEXT,
                password_reset_expires_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS subjects (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                professor TEXT,
                load_hours REAL,
                description TEXT,
                start_date TEXT,
                end_date TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS academic_tasks (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                subject_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                status TEXT NOT NULL,
                estimated_minutes INTEGER,
                actual_minutes INTEGER,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(subject_id) REFERENCES subjects(id),
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            """
        )

        conn.commit()


# ----------------------------- JWT / senhas ----------------------------------

def _b64url(data: bytes) -> str:
    import base64

    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")


def _b64url_decode(data: str) -> bytes:
    import base64

    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_jwt(payload: Dict[str, Any]) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    p = payload.copy()
    p["exp"] = int((_utc_now() + timedelta(hours=JWT_EXPIRES_HOURS)).timestamp())

    header_part = _b64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_part = _b64url(json.dumps(p, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_part}.{payload_part}".encode("utf-8")
    signature = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header_part}.{payload_part}.{_b64url(signature)}"


def decode_jwt(token: str) -> Dict[str, Any]:
    try:
        header_part, payload_part, signature_part = token.split(".")
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="token inválido") from exc

    signing_input = f"{header_part}.{payload_part}".encode("utf-8")
    expected_signature = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    provided_signature = _b64url_decode(signature_part)

    if not hmac.compare_digest(expected_signature, provided_signature):
        raise HTTPException(status_code=401, detail="assinatura de token inválida")

    payload = json.loads(_b64url_decode(payload_part).decode("utf-8"))
    if int(payload.get("exp", 0)) < int(_utc_now().timestamp()):
        raise HTTPException(status_code=401, detail="token expirado")
    return payload


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        salt, digest = password_hash.split("$", 1)
    except ValueError:
        return False
    new_digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return hmac.compare_digest(new_digest.hex(), digest)


def _send_reset_email(email: str, token: str) -> bool:
    """Envia o token por e-mail via SMTP, se configurado. Retorna True se enviou.

    Sem SMTP_HOST/SMTP_USER/SMTP_PASSWORD definidos, retorna False e a API expõe
    o token em modo local (desenvolvimento).
    """
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    if not host or not user or not password:
        return False
    # Valores de exemplo ainda no .env => trata como não configurado (modo local).
    if "seu_email" in user or "cole_aqui" in password:
        return False
    port = int(os.getenv("SMTP_PORT", "587"))
    sender = os.getenv("SMTP_FROM", user)
    try:
        msg = EmailMessage()
        msg["Subject"] = "EduTrack AI — Recuperação de senha"
        msg["From"] = sender
        msg["To"] = email
        msg.set_content(
            "Você solicitou a recuperação de senha no EduTrack AI.\n\n"
            f"Seu token de redefinição é: {token}\n\n"
            "Ele expira em 30 minutos. Se não foi você, ignore este e-mail."
        )
        context = ssl.create_default_context()
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls(context=context)
            server.login(user, password)
            server.send_message(msg)
        return True
    except Exception:
        return False


def get_current_user(authorization: Optional[str]) -> Dict[str, Any]:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="header Authorization ausente/inválido")
    token = authorization.split(" ", 1)[1].strip()
    payload = decode_jwt(token)
    user_id = payload.get("user_id")
    email = payload.get("email")
    if user_id is None or email is None:
        raise HTTPException(status_code=401, detail="token sem claims obrigatórias")
    return {"user_id": int(user_id), "email": str(email)}


# ----------------------------- modelos ---------------------------------------

class HealthResponse(BaseModel):
    status: str
    generated_at: str
    ai_enabled: bool


class RegisterRequest(BaseModel):
    email: str
    password: str = Field(..., min_length=6)


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    email: str
    token: str
    new_password: str = Field(..., min_length=6)


class SubjectCreate(BaseModel):
    subject_id: Optional[str] = None
    name: str
    professor: Optional[str] = None
    load_hours: Optional[float] = None
    description: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    professor: Optional[str] = None
    load_hours: Optional[float] = None
    description: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class TaskCreate(BaseModel):
    task_id: Optional[str] = None
    subject_id: str
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None
    status: str = "pending"
    estimated_minutes: Optional[int] = None
    actual_minutes: Optional[int] = None


class TaskUpdate(BaseModel):
    subject_id: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = None
    estimated_minutes: Optional[int] = None
    actual_minutes: Optional[int] = None


app = FastAPI(title="EduTrack AI — API local (FastAPI + SQLite)")


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        generated_at=_utc_now_iso(),
        ai_enabled=bool(os.getenv("ANTHROPIC_API_KEY")),
    )


# ----------------------------- auth ------------------------------------------

@app.post("/auth/register")
def register(payload: RegisterRequest = Body(...)) -> Dict[str, Any]:
    now = _utc_now_iso()
    email = payload.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="email inválido")

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE email=?", (email,))
        if cur.fetchone():
            raise HTTPException(status_code=409, detail="email já cadastrado")
        cur.execute(
            "INSERT INTO users (email, password_hash, created_at, updated_at) VALUES (?,?,?,?)",
            (email, hash_password(payload.password), now, now),
        )
        conn.commit()
        user_id = cur.lastrowid

    token = create_jwt({"user_id": user_id, "email": email})
    return {"ok": True, "token": token, "user": {"id": user_id, "email": email}}


@app.post("/auth/login")
def login(payload: LoginRequest = Body(...)) -> Dict[str, Any]:
    email = payload.email.strip().lower()
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, email, password_hash FROM users WHERE email=?", (email,))
        row = cur.fetchone()
        if row is None or not verify_password(payload.password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="credenciais inválidas")

    token = create_jwt({"user_id": int(row["id"]), "email": row["email"]})
    return {"ok": True, "token": token, "user": {"id": int(row["id"]), "email": row["email"]}}


@app.post("/auth/forgot-password")
def forgot_password(payload: ForgotPasswordRequest = Body(...)) -> Dict[str, Any]:
    now = _utc_now()
    expires = now + timedelta(minutes=30)
    email = payload.email.strip().lower()

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE email=?", (email,))
        if cur.fetchone() is None:
            # Resposta genérica para não revelar se o e-mail existe.
            return {"ok": True, "delivery": "email", "message": "Se o e-mail existir, enviaremos as instruções."}
        token = secrets.token_urlsafe(24)
        cur.execute(
            "UPDATE users SET password_reset_token=?, password_reset_expires_at=?, updated_at=? WHERE email=?",
            (token, expires.isoformat(), _utc_now_iso(), email),
        )
        conn.commit()

    if _send_reset_email(email, token):
        return {"ok": True, "delivery": "email", "message": "Enviamos um token de recuperação para seu e-mail."}

    # Sem SMTP configurado: modo local de desenvolvimento.
    return {"ok": True, "delivery": "local", "reset_token": token, "expires_at": expires.isoformat()}


@app.post("/auth/reset-password")
def reset_password(payload: ResetPasswordRequest = Body(...)) -> Dict[str, Any]:
    email = payload.email.strip().lower()
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT password_reset_token, password_reset_expires_at FROM users WHERE email=?",
            (email,),
        )
        row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="usuário não encontrado")

        token_db = row["password_reset_token"]
        expires_db = _iso_to_datetime(row["password_reset_expires_at"])
        if not token_db or token_db != payload.token:
            raise HTTPException(status_code=400, detail="token inválido")
        if not expires_db or expires_db < _utc_now():
            raise HTTPException(status_code=400, detail="token expirado")

        cur.execute(
            "UPDATE users SET password_hash=?, password_reset_token=NULL, "
            "password_reset_expires_at=NULL, updated_at=? WHERE email=?",
            (hash_password(payload.new_password), _utc_now_iso(), email),
        )
        conn.commit()

    return {"ok": True, "message": "senha redefinida com sucesso"}


# ----------------------------- subjects --------------------------------------

def _subject_row(cur: sqlite3.Cursor, subject_id: str, user_id: int) -> Optional[sqlite3.Row]:
    cur.execute("SELECT * FROM subjects WHERE id=? AND user_id=?", (subject_id, user_id))
    return cur.fetchone()


@app.post("/subjects")
def create_subject(payload: SubjectCreate = Body(...), authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    now = _utc_now_iso()
    if not payload.name.strip():
        raise HTTPException(status_code=400, detail="name é obrigatório")

    subject_id = payload.subject_id or _new_id("sub")

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO subjects (id, user_id, name, professor, load_hours, description,
                                  start_date, end_date, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)
            """,
            (
                subject_id,
                user["user_id"],
                payload.name.strip(),
                payload.professor,
                payload.load_hours,
                payload.description,
                payload.start_date,
                payload.end_date,
                now,
                now,
            ),
        )
        conn.commit()
        row = _subject_row(cur, subject_id, user["user_id"])

    return {"ok": True, "subject_id": subject_id, "subject": dict(row) if row else None}


@app.get("/subjects")
def list_subjects(search: Optional[str] = Query(default=None), authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        if search:
            like = f"%{search.strip()}%"
            cur.execute(
                "SELECT * FROM subjects WHERE user_id=? AND (name LIKE ? OR professor LIKE ? OR description LIKE ?) ORDER BY created_at DESC",
                (user["user_id"], like, like, like),
            )
        else:
            cur.execute("SELECT * FROM subjects WHERE user_id=? ORDER BY created_at DESC", (user["user_id"],))
        rows = cur.fetchall()
    return {"items": [dict(r) for r in rows]}


@app.put("/subjects/{subject_id}")
def update_subject(subject_id: str, payload: SubjectUpdate = Body(...), authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    fields = payload.model_dump(exclude_unset=True)
    if "name" in fields and not str(fields["name"]).strip():
        raise HTTPException(status_code=400, detail="name não pode ser vazio")

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        if _subject_row(cur, subject_id, user["user_id"]) is None:
            raise HTTPException(status_code=404, detail="subject não encontrado")

        if fields:
            sets = ", ".join(f"{k}=?" for k in fields)
            values = list(fields.values()) + [_utc_now_iso(), subject_id, user["user_id"]]
            cur.execute(
                f"UPDATE subjects SET {sets}, updated_at=? WHERE id=? AND user_id=?",
                tuple(values),
            )
            conn.commit()
        row = _subject_row(cur, subject_id, user["user_id"])

    return {"ok": True, "subject": dict(row) if row else None}


@app.delete("/subjects/{subject_id}")
def delete_subject(subject_id: str, authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM academic_tasks WHERE subject_id=? AND user_id=?", (subject_id, user["user_id"]))
        cur.execute("DELETE FROM subjects WHERE id=? AND user_id=?", (subject_id, user["user_id"]))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="subject não encontrado")
    return {"ok": True}


# ----------------------------- academic_tasks --------------------------------

def _task_row(cur: sqlite3.Cursor, task_id: str, user_id: int) -> Optional[sqlite3.Row]:
    cur.execute("SELECT * FROM academic_tasks WHERE id=? AND user_id=?", (task_id, user_id))
    return cur.fetchone()


@app.post("/academic_tasks")
def create_task(payload: TaskCreate = Body(...), authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    if not payload.title.strip():
        raise HTTPException(status_code=400, detail="title é obrigatório")
    if payload.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="status inválido")

    now = _utc_now_iso()
    task_id = payload.task_id or _new_id("task")

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        if _subject_row(cur, payload.subject_id, user["user_id"]) is None:
            raise HTTPException(status_code=404, detail="subject não encontrado")

        cur.execute(
            """
            INSERT INTO academic_tasks (id, user_id, subject_id, title, description, due_date,
                                        status, estimated_minutes, actual_minutes, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                task_id,
                user["user_id"],
                payload.subject_id,
                payload.title.strip(),
                payload.description,
                payload.due_date,
                payload.status,
                payload.estimated_minutes,
                payload.actual_minutes,
                now,
                now,
            ),
        )
        conn.commit()
        row = _task_row(cur, task_id, user["user_id"])

    return {"ok": True, "task_id": task_id, "task": dict(row) if row else None}


@app.get("/academic_tasks")
def list_tasks(
    status: Optional[str] = Query(default=None),
    due_date_from: Optional[str] = Query(default=None),
    due_date_to: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    subject_id: Optional[str] = Query(default=None),
    authorization: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = get_current_user(authorization)

    conditions = ["user_id=?"]
    values: List[Any] = [user["user_id"]]

    if status:
        conditions.append("status=?")
        values.append(status)
    if subject_id:
        conditions.append("subject_id=?")
        values.append(subject_id)
    if due_date_from:
        conditions.append("due_date >= ?")
        values.append(due_date_from)
    if due_date_to:
        conditions.append("due_date <= ?")
        values.append(due_date_to)
    if q:
        conditions.append("(title LIKE ? OR description LIKE ?)")
        like = f"%{q.strip()}%"
        values.extend([like, like])

    sql = f"SELECT * FROM academic_tasks WHERE {' AND '.join(conditions)} ORDER BY created_at DESC"
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(sql, tuple(values))
        rows = cur.fetchall()

    return {"items": [dict(r) for r in rows]}


@app.put("/academic_tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdate = Body(...), authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    fields = payload.model_dump(exclude_unset=True)

    if "status" in fields and fields["status"] not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="status inválido")
    if "title" in fields and not str(fields["title"]).strip():
        raise HTTPException(status_code=400, detail="title não pode ser vazio")

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        if _task_row(cur, task_id, user["user_id"]) is None:
            raise HTTPException(status_code=404, detail="task não encontrada")
        if "subject_id" in fields and _subject_row(cur, str(fields["subject_id"]), user["user_id"]) is None:
            raise HTTPException(status_code=404, detail="subject não encontrado")

        if fields:
            sets = ", ".join(f"{k}=?" for k in fields)
            values = list(fields.values()) + [_utc_now_iso(), task_id, user["user_id"]]
            cur.execute(
                f"UPDATE academic_tasks SET {sets}, updated_at=? WHERE id=? AND user_id=?",
                tuple(values),
            )
            conn.commit()
        row = _task_row(cur, task_id, user["user_id"])

    return {"ok": True, "task": dict(row) if row else None}


@app.delete("/academic_tasks/{task_id}")
def delete_task(task_id: str, authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM academic_tasks WHERE id=? AND user_id=?", (task_id, user["user_id"]))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="task não encontrada")
    return {"ok": True}


# ----------------------------- dashboard & insights --------------------------

@app.get("/dashboard/progress")
def dashboard_progress(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)

    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, name, load_hours FROM subjects WHERE user_id=?", (user["user_id"],))
        subjects = [{"id": r["id"], "name": r["name"], "load_hours": r["load_hours"]} for r in cur.fetchall()]

        cur.execute("SELECT id, subject_id, status FROM academic_tasks WHERE user_id=?", (user["user_id"],))
        academic_tasks = [{"id": r["id"], "subject_id": r["subject_id"], "status": r["status"]} for r in cur.fetchall()]

        cur.execute(
            "SELECT subject_id, COALESCE(SUM(actual_minutes), 0) AS total_minutes "
            "FROM academic_tasks WHERE user_id=? GROUP BY subject_id",
            (user["user_id"],),
        )
        time_rows = cur.fetchall()

    progress = calculate_progress_by_subject(subjects=subjects, academic_tasks=academic_tasks)
    minutes_map = {r["subject_id"]: int(r["total_minutes"] or 0) for r in time_rows}
    chart = [
        {"subject_id": s["id"], "subject_name": s["name"], "actual_minutes": minutes_map.get(s["id"], 0)}
        for s in subjects
    ]
    return {**progress, "time_spent_chart": chart}


@app.get("/insights")
def get_insights(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    user = get_current_user(authorization)
    with closing(get_conn()) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT t.subject_id, s.name AS subject_name,
                   COALESCE(SUM(t.estimated_minutes), 0) AS estimated,
                   COALESCE(SUM(t.actual_minutes), 0) AS actual
            FROM academic_tasks t
            JOIN subjects s ON s.id = t.subject_id
            WHERE t.user_id=?
            GROUP BY t.subject_id, s.name
            """,
            (user["user_id"],),
        )
        rows = [dict(r) for r in cur.fetchall()]

    return generate_insights(rows)
