"""Testa o envio de e-mail SMTP configurado no .env.

Uso (na raiz do projeto):
    python -m python_ai.send_test_email                # envia para o próprio SMTP_USER
    python -m python_ai.send_test_email destino@x.com  # envia para outro endereço

Mostra um diagnóstico claro de sucesso ou erro de configuração.
"""

from __future__ import annotations

import os
import sys

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from python_ai.web_app import _send_reset_email  # reaproveita o envio real


def main() -> int:
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM", user)
    to = sys.argv[1] if len(sys.argv) > 1 else (user or "")

    print("== Configuração detectada ==")
    print(f"  SMTP_HOST   = {host}")
    print(f"  SMTP_PORT   = {os.getenv('SMTP_PORT', '587')}")
    print(f"  SMTP_USER   = {user}")
    print(f"  SMTP_FROM   = {sender}")
    print(f"  SMTP_PASSWORD = {'(definida)' if password else '(VAZIA)'}")
    print(f"  Destino     = {to}\n")

    if not host or not user or not password or "cole_aqui" in (password or "") or "seu_email" in (user or ""):
        print("[FALHA] Configuração incompleta. Preencha SMTP_USER, SMTP_PASSWORD e SMTP_FROM no .env.")
        return 1
    if not to:
        print("[FALHA] Informe um destinatário ou defina SMTP_USER no .env.")
        return 1

    ok = _send_reset_email(to, "TOKEN-DE-TESTE-123")
    if ok:
        print(f"[OK] E-mail de teste enviado com sucesso para {to}. Verifique a caixa de entrada (e o spam).")
        return 0
    print(
        "[FALHA] Falha ao enviar. Causas comuns:\n"
        "  - Senha de app incorreta (use a senha de 16 caracteres, não a senha normal).\n"
        "  - Verificação em 2 etapas não ativada na conta Google.\n"
        "  - Provedor bloqueou o login. Confira host/porta."
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
