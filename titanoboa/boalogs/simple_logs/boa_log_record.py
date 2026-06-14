from collections.abc import Mapping
from typing import Any
import datetime as dt

from dataclasses import dataclass

from titanoboa.boalogs.simple_logs.boa_log_level import LogLevel


@dataclass(frozen=True)
class BoaLogRecord:
    """
    Representa um único registro de log contendo todos os dados e metadados.

    Atributos:
        level: O nível de severidade do log.
        message: A mensagem principal a ser registrada.
        data: Dados e argumentos adicionais informativos.
        context: Um dicionário contendo campos de contexto adicionais.
        logger_name: O nome do logger que gerou o registro.
        timestamp: O momento exato (datetime) em que o log foi criado.
        exception: Uma possível instância de exceção associada ao log.
    """

    level: LogLevel
    message: Any
    data: tuple[Any, ...]
    context: Mapping[str, Any]
    logger_name: str | None
    timestamp: dt.datetime
    exception: BaseException | None = None
