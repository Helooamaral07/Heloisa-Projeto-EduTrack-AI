from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class SubjectProgress:
    subject_id: str
    subject_name: str
    load_hours: float
    total_tasks: int
    completed_tasks: int
    progress_percent: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "subject_id": self.subject_id,
            "subject_name": self.subject_name,
            "load_hours": self.load_hours,
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "progress_percent": self.progress_percent,
        }


def _as_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def calculate_progress_by_subject(
    *,
    subjects: List[Dict[str, Any]],
    academic_tasks: List[Dict[str, Any]],
    completed_status: str = "completed",
) -> Dict[str, Any]:
    """Progresso por disciplina (% de tarefas concluídas) + progresso geral
    ponderado pela carga horária.

    O progresso ponderado faz disciplinas com maior carga horária influenciarem
    mais o indicador agregado. Sem carga horária informada, usa peso uniforme.
    """

    tasks_by_subject: Dict[str, List[Dict[str, Any]]] = {}
    for t in academic_tasks:
        sid = str(t.get("subject_id"))
        tasks_by_subject.setdefault(sid, []).append(t)

    out_subjects: List[SubjectProgress] = []
    for s in subjects:
        sid = str(s.get("id") or s.get("subject_id"))
        name = str(s.get("name") or s.get("subject_name") or "")
        load_hours = _as_float(s.get("load_hours"))
        tasks = tasks_by_subject.get(sid, [])
        total = len(tasks)
        completed = sum(1 for t in tasks if str(t.get("status")) == completed_status)
        progress = 0.0 if total == 0 else (completed / total) * 100.0
        out_subjects.append(
            SubjectProgress(
                subject_id=sid,
                subject_name=name,
                load_hours=load_hours,
                total_tasks=total,
                completed_tasks=completed,
                progress_percent=round(progress, 2),
            )
        )

    # Progresso geral simples (média das disciplinas com tarefas) e ponderado.
    rated = [sp for sp in out_subjects if sp.total_tasks > 0]
    overall_simple = (
        round(sum(sp.progress_percent for sp in rated) / len(rated), 2) if rated else 0.0
    )

    total_weight = sum(sp.load_hours for sp in rated)
    if rated and total_weight > 0:
        weighted = sum(sp.progress_percent * sp.load_hours for sp in rated) / total_weight
        weighted_progress = round(weighted, 2)
    else:
        weighted_progress = overall_simple

    return {
        "generated_at": _utc_now_iso(),
        "subjects": [sp.to_dict() for sp in out_subjects],
        "overall_progress_percent": overall_simple,
        "weighted_progress_percent": weighted_progress,
    }


if __name__ == "__main__":
    example_subjects = [
        {"id": "s1", "name": "Python", "load_hours": 80},
        {"id": "s2", "name": "Redes", "load_hours": 40},
    ]
    example_tasks = [
        {"id": "t1", "subject_id": "s1", "status": "completed"},
        {"id": "t2", "subject_id": "s1", "status": "in_progress"},
        {"id": "t3", "subject_id": "s1", "status": "pending"},
        {"id": "t4", "subject_id": "s2", "status": "completed"},
    ]

    import json

    print(json.dumps(calculate_progress_by_subject(subjects=example_subjects, academic_tasks=example_tasks), indent=2, ensure_ascii=False))
