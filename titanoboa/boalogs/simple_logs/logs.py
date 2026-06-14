from __future__ import annotations

import dataclasses
import datetime as dt
import json
import os
import pprint
import sys
import traceback
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Callable, Literal, TextIO

from titanoboa.boalogs.simple_logs.boa_log_level import LogLevel
from titanoboa.boalogs.simple_logs.boa_log_record import BoaLogRecord

from ...constants.constants import (
    TITANOBOA_LOG_CRITICAL,
    TITANOBOA_LOG_DEBUG,
    TITANOBOA_LOG_ERROR,
    TITANOBOA_LOG_INFO,
    TITANOBOA_LOG_SUCCESS,
    TITANOBOA_LOG_TRACE,
    TITANOBOA_LOG_WARNING,
)

DEFAULT_THEME: dict[str, str] = {
    "trace": "\033[90m",
    "debug": "\033[36m",
    "info": "\033[34m",
    "success": "\033[32m",
    "warning": "\033[33m",
    "error": "\033[31m",
    "critical": "\033[97;41m",
    "timestamp": "\033[90m",
    "name": "\033[35m",
    "separator": "\033[90m",
    "reset": "\033[0m",
}


@dataclass
class TitanoboaLogs:
    """
    Gerenciador principal responsável pela emissão e formatação de logs.

    Atributos:
        name: O nome do logger.
        level: O nível mínimo de log para que a mensagem seja processada.
        stream: O fluxo de saída textual (por padrão utiliza sys.stdout).
        use_color: Define explicitamente se as cores ANSI devem ser usadas.
        style: O formato de saída dos logs ("pretty" para visual ou "json" para estruturado).
        include_timestamp: Se verdadeiro, inclui a hora formatada no log.
        include_level: Se verdadeiro, inclui o nome do nível de log.
        include_name: Se verdadeiro, inclui o nome do logger configurado.
        timestamp_format: String de formato de data e hora para exibição.
        theme: Um mapeamento de nomes de cores para os respectivos códigos ANSI de cor.
        serializer: Função customizada para transformar objetos desconhecidos em string.
        default_context: Variáveis de contexto que são inseridas em todos os logs.
        pretty_width: Largura limite da linha para formatação de objetos usando `pprint`.
    """

    name: str | None = "titanoboa"
    level: LogLevel | str | int = "info"
    stream: TextIO | None = None
    use_color: bool | None = None
    style: Literal["pretty", "json"] = "pretty"
    include_timestamp: bool = True
    include_level: bool = True
    include_name: bool = True
    timestamp_format: str = "%Y-%m-%d %H:%M:%S"
    theme: Mapping[str, str] | None = None
    serializer: Callable[[Any], str] | None = None
    default_context: Mapping[str, Any] = field(default_factory=dict)
    pretty_width: int = 88

    def __post_init__(self) -> None:
        """Validações de tipos e inicialização interna de configurações."""
        self.level = LogLevel.parse(self.level)
        self.stream = self.stream or sys.stdout
        self.theme = {**DEFAULT_THEME, **dict(self.theme or {})}

        if self.style not in {"pretty", "json"}:
            raise ValueError("style must be 'pretty' or 'json'")

        if self.use_color is None:
            self.use_color = self._stream_supports_color()

    def trace(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível TRACE."""
        self.log(LogLevel.TRACE, message, *data, **fields)

    def debug(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível DEBUG."""
        self.log(LogLevel.DEBUG, message, *data, **fields)

    def info(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível INFO."""
        self.log(LogLevel.INFO, message, *data, **fields)

    def success(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível SUCCESS."""
        self.log(LogLevel.SUCCESS, message, *data, **fields)

    def warning(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível WARNING."""
        self.log(LogLevel.WARNING, message, *data, **fields)

    def warn(self, message: Any, *data: Any, **fields: Any) -> None:
        """Apelido para emissão de log no nível WARNING."""
        self.warning(message, *data, **fields)

    def error(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível ERROR."""
        self.log(LogLevel.ERROR, message, *data, **fields)

    def critical(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de log no nível CRITICAL."""
        self.log(LogLevel.CRITICAL, message, *data, **fields)

    def exception(self, message: Any, *data: Any, **fields: Any) -> None:
        """Emite uma mensagem de erro em log injetando a exceção ativa."""
        fields.setdefault("exc_info", True)
        self.log(LogLevel.ERROR, message, *data, **fields)

    def log(
        self,
        level: LogLevel | str | int,
        message: Any,
        *data: Any,
        context: Mapping[str, Any] | None = None,
        exc_info: (
            bool | BaseException | tuple[type[BaseException], BaseException, Any] | None
        ) = None,
        **fields: Any,
    ) -> None:
        """
        Método base para avaliar e emitir o registro de log internamente.

        Args:
            level: O nível de log da mensagem sendo reportada.
            message: A mensagem central a registrar.
            *data: Itens extras que serão anexados à mensagem.
            context: O contexto opcional para mesclar com o de instância.
            exc_info: Dados de exceção para anexar no registro de log.
            **fields: Chaves e valores soltos compondo o contexto daquele log.
        """
        parsed_level = LogLevel.parse(level)
        if not self.is_enabled_for(parsed_level):
            return

        merged_context = {
            **dict(self.default_context),
            **dict(context or {}),
            **fields,
        }
        exception = self._extract_exception(exc_info)
        record = BoaLogRecord(
            level=parsed_level,
            message=message,
            data=data,
            context=merged_context,
            logger_name=self.name,
            timestamp=dt.datetime.now(dt.timezone.utc).astimezone(),
            exception=exception,
        )

        rendered = self.format(record)
        self.stream.write(rendered + "\n")

        if exception is not None and self.style == "pretty":
            self.stream.write(self._format_exception(exception) + "\n")

        self.stream.flush()

    def bind(self, **context: Any) -> TitanoboaLogs:
        """
        Retorna um novo logger com o contexto atual mesclado aos novos campos de contexto.

        Args:
            **context: Novos dados de contexto anexados ao logger filho.

        Returns:
            Uma nova instância separada de `BoaLogs`.
        """
        return TitanoboaLogs(
            name=self.name,
            level=self.level,
            stream=self.stream,
            use_color=self.use_color,
            style=self.style,
            include_timestamp=self.include_timestamp,
            include_level=self.include_level,
            include_name=self.include_name,
            timestamp_format=self.timestamp_format,
            theme=self.theme,
            serializer=self.serializer,
            default_context={**dict(self.default_context), **context},
            pretty_width=self.pretty_width,
        )

    def set_level(self, level: LogLevel | str | int) -> None:
        """
        Modifica o nível mínimo de log ativo dinamicamente.

        Args:
            level: O novo nível de tolerância dos logs (ex: "DEBUG").
        """
        self.level = LogLevel.parse(level)

    def is_enabled_for(self, level: LogLevel | str | int) -> bool:
        """
        Checa se o nível de log pode ser processado pelas configurações atuais.

        Args:
            level: O nível de severidade a testar.

        Returns:
            `True` caso o log seja emitido, `False` caso contrário.
        """
        return LogLevel.parse(level) >= self.level

    def format(self, record: BoaLogRecord) -> str:
        """
        Formata um registro bruto em texto.

        Args:
            record: O registro formatável do respectivo log.

        Returns:
            A string do log perfeitamente formatada (como pretty ou json).
        """
        if self.style == "json":
            return self._format_json(record)

        return self._format_pretty(record)

    def _format_pretty(self, record: BoaLogRecord) -> str:
        """Efetua a formatação do registro para console humano."""
        pieces: list[str] = []
        separator = self._color("separator", " | ")

        if self.include_timestamp:
            timestamp = record.timestamp.strftime(self.timestamp_format)
            pieces.append(self._color("timestamp", timestamp))

        if self.include_level:
            pieces.append(
                self._color(record.level.name.lower(), f"{record.level.name:<8}")
            )

        if self.include_name and record.logger_name:
            pieces.append(self._color("name", record.logger_name))

        header = separator.join(pieces)
        body = self._stringify(record.message)

        if record.data:
            extra_data = " ".join(self._stringify(value) for value in record.data)
            body = f"{body} {self._color('separator', '->')} {extra_data}"

        if record.context:
            context = " ".join(
                f"{key}={self._stringify(value, quote_strings=True)}"
                for key, value in record.context.items()
            )
            body = f"{body} {self._color('separator', '|')} {context}"

        if header:
            return f"{header}{separator}{body}"

        return body

    def _format_json(self, record: BoaLogRecord) -> str:
        """Efetua a formatação do registro para JSON padronizado."""
        payload: dict[str, Any] = {
            "timestamp": record.timestamp.isoformat(),
            "level": record.level.name.lower(),
            "message": record.message,
            "data": record.data,
            "context": dict(record.context),
        }

        if record.logger_name:
            payload["logger"] = record.logger_name

        if record.exception is not None:
            payload["exception"] = {
                "type": type(record.exception).__name__,
                "message": str(record.exception),
            }

        return json.dumps(payload, ensure_ascii=False, default=self._json_default)

    def _stringify(self, value: Any, *, quote_strings: bool = False) -> str:
        """Renderiza com fallback e segurança objetos para string."""
        if self.serializer is not None:
            return self.serializer(value)

        if isinstance(value, str):
            return repr(value) if quote_strings else value

        normalized = self._normalize(value)

        if normalized is value and not isinstance(
            value, (dict, list, int, float, bool, type(None))
        ):
            return repr(value)

        try:
            return json.dumps(
                normalized, ensure_ascii=False, default=self._json_default
            )
        except TypeError:
            return pprint.pformat(value, width=self.pretty_width, compact=True)

    def _normalize(self, value: Any) -> Any:
        """Normaliza tipos de dados complexos para primitivos do Python."""
        if dataclasses.is_dataclass(value) and not isinstance(value, type):
            return dataclasses.asdict(value)

        if isinstance(value, Mapping):
            return dict(value)

        if isinstance(value, tuple):
            return list(value)

        if isinstance(value, set):
            return sorted(value, key=repr)

        return value

    def _json_default(self, value: Any) -> Any:
        """Callback default para tratamento de conversões não suportadas por JSON."""
        normalized = self._normalize(value)

        if normalized is not value:
            return normalized

        if isinstance(value, BaseException):
            return {
                "type": type(value).__name__,
                "message": str(value),
            }

        return repr(value)

    def _extract_exception(
        self,
        exc_info: (
            bool | BaseException | tuple[type[BaseException], BaseException, Any] | None
        ),
    ) -> BaseException | None:
        """Captura informações ou extrai erros de exceção a partir do exc_info."""
        if exc_info is None or exc_info is False:
            return None

        if exc_info is True:
            current = sys.exc_info()[1]
            return current if isinstance(current, BaseException) else None

        if isinstance(exc_info, BaseException):
            return exc_info

        if isinstance(exc_info, tuple) and len(exc_info) >= 2:
            exception = exc_info[1]
            return exception if isinstance(exception, BaseException) else None

        return None

    def _format_exception(self, exception: BaseException) -> str:
        """Converte a exceção e sua pilha inteira em texto formatado."""
        lines = traceback.format_exception(
            type(exception), exception, exception.__traceback__
        )
        text = "".join(lines).rstrip()
        return self._color("error", text)

    def _color(self, key: str, value: str) -> str:
        """Injeta cores nas partes de um texto baseadas no tema caso suportado."""
        if not self.use_color:
            return value

        color = dict(self.theme or {}).get(key, "")
        reset = dict(self.theme or {}).get("reset", "")
        if not color:
            return value

        return f"{color}{value}{reset}"

    def _stream_supports_color(self) -> bool:
        """Detecta se o console possui capacidade para suporte de cores."""
        if os.getenv("NO_COLOR"):
            return False

        isatty = getattr(self.stream, "isatty", None)
        return bool(isatty and isatty())
