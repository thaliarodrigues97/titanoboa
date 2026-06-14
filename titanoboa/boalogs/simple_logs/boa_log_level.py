from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

from ...constants.constants import (
    TITANOBOA_LOG_CRITICAL,
    TITANOBOA_LOG_DEBUG,
    TITANOBOA_LOG_ERROR,
    TITANOBOA_LOG_INFO,
    TITANOBOA_LOG_SUCCESS,
    TITANOBOA_LOG_TRACE,
    TITANOBOA_LOG_WARNING,
)


@dataclass(frozen=True)
class LogLevel(IntEnum):
    """Enumeração que representa os níveis de severidade dos logs."""

    TRACE = TITANOBOA_LOG_TRACE
    DEBUG = TITANOBOA_LOG_DEBUG
    INFO = TITANOBOA_LOG_INFO
    SUCCESS = TITANOBOA_LOG_SUCCESS
    WARNING = TITANOBOA_LOG_WARNING
    ERROR = TITANOBOA_LOG_ERROR
    CRITICAL = TITANOBOA_LOG_CRITICAL

    @classmethod
    def parse(cls, value: LogLevel | str | int) -> LogLevel:
        """
        Converte um valor fornecido na enumeração `LogLevel`.

        Args:
            value: O nível de log (instância de `LogLevel`, string ou inteiro).

        Returns:
            A instância correspondente de `LogLevel`.

        Raises:
            ValueError: Se o valor fornecido for inválido ou desconhecido.
        """
        if isinstance(value, LogLevel):
            return value

        if isinstance(value, int):
            try:
                return cls(value)
            except ValueError as exc:
                raise ValueError(f"Unknown log level value: {value}") from exc

        normalized = str(value).strip().upper()
        aliases = {
            "WARN": "WARNING",
            "FATAL": "CRITICAL",
        }

        normalized = aliases.get(normalized, normalized)

        try:
            return cls[normalized]
        except KeyError as exc:
            valid = ", ".join(level.name.lower() for level in cls)
            raise ValueError(
                f"Unknown log level '{value}'. Valid levels: {valid}"
            ) from exc
