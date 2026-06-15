"""Geração de insights educacionais.

Estratégia: usa a Claude API (Anthropic) quando há `ANTHROPIC_API_KEY` para
produzir recomendações em linguagem natural a partir da comparação entre tempo
estimado e tempo real por disciplina. Sem chave (ou em caso de falha), cai numa
heurística determinística — o app nunca quebra.

O provedor de IA fica isolado neste módulo para facilitar troca futura.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

DEFAULT_MODEL = os.getenv("EDUTRACK_AI_MODEL", "claude-opus-4-8")
AI_TIMEOUT_SECONDS = 25.0


def _delta_percent(estimated: int, actual: int) -> float:
    if estimated <= 0:
        return 0.0
    return round(((actual - estimated) / estimated) * 100.0, 2)


def build_metrics(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normaliza linhas (subject_id, subject_name, estimated, actual) em métricas."""
    metrics: List[Dict[str, Any]] = []
    for r in rows:
        estimated = int(r.get("estimated") or 0)
        actual = int(r.get("actual") or 0)
        metrics.append(
            {
                "subject_id": r.get("subject_id"),
                "subject_name": r.get("subject_name"),
                "estimated_minutes": estimated,
                "actual_minutes": actual,
                "delta_percent": _delta_percent(estimated, actual),
            }
        )
    return metrics


def heuristic_recommendations(metrics: List[Dict[str, Any]]) -> List[str]:
    """Recomendações determinísticas (fallback, sem LLM)."""
    recommendations: List[str] = []
    for m in metrics:
        est = m["estimated_minutes"]
        act = m["actual_minutes"]
        delta = m["delta_percent"]
        name = m["subject_name"]
        if est > 0 and act > est:
            recommendations.append(
                f"Você está levando {delta}% a mais de tempo em {name} do que o "
                f"planejado. Reorganize seu cronograma e priorize as tarefas desta disciplina."
            )
        elif est > 0 and act < est:
            recommendations.append(
                f"Bom desempenho em {name}: tempo real {abs(delta)}% abaixo do estimado. "
                f"Considere aproveitar a folga para revisar conteúdos mais difíceis."
            )
        elif est > 0:
            recommendations.append(
                f"Em {name} seu tempo real está alinhado ao estimado. Mantenha o ritmo."
            )
    if not recommendations:
        recommendations.append(
            "Cadastre tempo estimado e real nas tarefas para gerar recomendações personalizadas."
        )
    return recommendations


def _has_time_data(metrics: List[Dict[str, Any]]) -> bool:
    return any((m["estimated_minutes"] or m["actual_minutes"]) for m in metrics)


def _ai_recommendations(metrics: List[Dict[str, Any]], *, model: str) -> Optional[List[str]]:
    """Chama a Claude API. Retorna None se indisponível/erro (aciona fallback)."""
    try:
        import anthropic  # import tardio: dependência opcional
    except ImportError:
        return None

    if not os.getenv("ANTHROPIC_API_KEY"):
        return None

    try:
        client = anthropic.Anthropic().with_options(timeout=AI_TIMEOUT_SECONDS)

        system = (
            "Você é um coach de estudos do app EduTrack AI. Recebe métricas por disciplina "
            "comparando tempo estimado e tempo real (em minutos). Gere recomendações curtas, "
            "específicas, práticas e motivadoras em português do Brasil, citando o nome da "
            "disciplina e o desvio percentual quando relevante. Responda SOMENTE com um array "
            'JSON de strings, por exemplo: ["...", "..."]. Sem texto fora do JSON.'
        )
        user = (
            "Métricas das disciplinas (JSON):\n"
            + json.dumps(metrics, ensure_ascii=False)
            + "\n\nGere de 2 a 5 recomendações priorizando disciplinas com maior atraso."
        )

        message = client.messages.create(
            model=model,
            max_tokens=1024,
            system=system,
            messages=[{"role": "user", "content": user}],
        )

        text = "".join(block.text for block in message.content if block.type == "text").strip()
        if text.startswith("```"):
            # remove cercas de código eventuais
            text = text.strip("`")
            text = text[text.find("[") : text.rfind("]") + 1]
        parsed = json.loads(text)
        recs = [str(x).strip() for x in parsed if str(x).strip()]
        return recs or None
    except Exception:
        # Qualquer falha (rede, auth, parsing) aciona o fallback heurístico.
        return None


def generate_insights(rows: List[Dict[str, Any]], *, model: str = DEFAULT_MODEL) -> Dict[str, Any]:
    """Retorna {generated_at, source, items, recommendations}."""
    from datetime import datetime, timezone

    metrics = build_metrics(rows)
    generated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    if not _has_time_data(metrics):
        return {
            "generated_at": generated_at,
            "source": "none",
            "items": metrics,
            "recommendations": [
                "Cadastre tempo estimado e real nas tarefas para gerar recomendações personalizadas."
            ],
        }

    ai = _ai_recommendations(metrics, model=model)
    if ai is not None:
        return {
            "generated_at": generated_at,
            "source": "ai",
            "model": model,
            "items": metrics,
            "recommendations": ai,
        }

    return {
        "generated_at": generated_at,
        "source": "heuristic",
        "items": metrics,
        "recommendations": heuristic_recommendations(metrics),
    }
