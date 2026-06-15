"""Servidor estático: serve a SPA web e expõe a API do EduTrack AI.

Execute na raiz do projeto:
    uvicorn python_ai.web_frontend:app --reload --port 8000
e abra http://localhost:8000
"""

import os

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from python_ai.web_app import app

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_WEB_DIR = os.path.join(_PROJECT_ROOT, "frontend_web")

app.mount("/web", StaticFiles(directory=_WEB_DIR), name="web")


@app.get("/")
def root_index() -> FileResponse:
    # no-store evita que o navegador sirva uma versão em cache da SPA.
    return FileResponse(
        os.path.join(_WEB_DIR, "index.html"),
        headers={"Cache-Control": "no-store, max-age=0"},
    )
