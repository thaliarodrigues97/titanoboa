from __future__ import annotations

import datetime as dt
import json
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, TextIO


@dataclass(frozen=True)
class AuditLogRecord:
    """
    Representa um registro de auditoria imutável (frozen=True) para compliance.

    Atributos:
        timestamp: O momento exato (datetime) em que o evento ocorreu.
        actor: Identificação de quem realizou a ação (ex: ID do usuário, email, ou um dicionário).
        action: A ação que foi realizada (ex: "CREATE", "UPDATE", "DELETE", "LOGIN").
        target: O objeto/recurso que sofreu a ação (ex: "User:123", "Order:999").
        source: A classe, módulo ou serviço que acionou o log.
        changes: O que foi modificado, idealmente contendo o estado anterior e o novo (ex: {"old": "A", "new": "B"}).
        context: Dicionário contendo campos extras (ex: IP, User-Agent, Session ID).
    """

    timestamp: dt.datetime
    actor: str | Mapping[str, Any]
    action: str
    target: str
    source: str
    changes: Mapping[str, Any]
    context: Mapping[str, Any]


@dataclass
class TitanoboaAuditLogger:
    """
    Gerenciador responsável pela emissão de logs de auditoria padronizados.
    Sempre gera saídas no formato estruturado (JSON) para fácil ingestão em monitoramento e SIEM.
    """

    name: str = "audit"
    stream: TextIO | None = None
    default_context: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Inicialização de dependências internas."""
        self.stream = self.stream or sys.stdout

    def log(
        self,
        actor: str | Mapping[str, Any],
        action: str,
        target: str,
        source: str,
        changes: Mapping[str, Any] | None = None,
        context: Mapping[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Emite um evento de auditoria padronizado e imutável."""
        merged_context = {
            **dict(self.default_context),
            **dict(context or {}),
            **kwargs,
        }

        record = AuditLogRecord(
            timestamp=dt.datetime.now(dt.timezone.utc).astimezone(),
            actor=actor,
            action=action,
            target=target,
            source=source,
            changes=changes or {},
            context=merged_context,
        )

        payload = self._format(record)
        self.stream.write(payload + "\n")
        self.stream.flush()

    def _format(self, record: AuditLogRecord) -> str:
        """Transforma o registro de auditoria em um JSON seguro e estruturado."""
        payload = {
            "type": "audit",
            "logger": self.name,
            "timestamp": record.timestamp.isoformat(),
            "actor": record.actor,
            "action": record.action,
            "target": record.target,
            "source": record.source,
            "changes": dict(record.changes),
            "context": dict(record.context),
        }

        return json.dumps(payload, ensure_ascii=False, default=str)
