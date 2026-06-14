from .audit_logs.boa_audit_logs import TitanoboaAuditLogger, AuditLogRecord
from .simple_logs.logs import (
    TITANOBOA_LOG_CRITICAL,
    TITANOBOA_LOG_DEBUG,
    TITANOBOA_LOG_ERROR,
    TITANOBOA_LOG_INFO,
    TITANOBOA_LOG_SUCCESS,
    TITANOBOA_LOG_TRACE,
    TITANOBOA_LOG_WARNING,
    BoaLogRecord,
    TitanoboaLogs,
    LogLevel,
)

__all__ = [
    "TitanoboaAuditLogger",
    "AuditLogRecord",
    "BoaLogRecord",
    "TitanoboaLogs",
    "LogLevel",
    "TITANOBOA_LOG_TRACE",
    "TITANOBOA_LOG_DEBUG",
    "TITANOBOA_LOG_INFO",
    "TITANOBOA_LOG_SUCCESS",
    "TITANOBOA_LOG_WARNING",
    "TITANOBOA_LOG_ERROR",
    "TITANOBOA_LOG_CRITICAL",
]

__version__ = "0.1.0"
