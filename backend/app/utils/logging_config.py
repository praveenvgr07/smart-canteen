import logging
import re
from collections.abc import Iterable
from typing import ClassVar


class SecretRedactingFilter(logging.Filter):
    """Redact sensitive tokens, passwords, and secrets from log output."""

    _PATTERNS: ClassVar[list[tuple[re.Pattern[str], str]]] = [
        (re.compile(r"(Bearer\s+)[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+", re.IGNORECASE), r"\1[REDACTED]"),
        (re.compile(r"(['\"]?(?:password|passwd|pwd|secret|token|authorization|jwt_secret_key|db_password)['\"]?\s*[:=]\s*)['\"]?[^'\"\s,}]+['\"]?", re.IGNORECASE), r"\1[REDACTED]"),
    ]

    def __init__(self, extra_secrets: Iterable[str] = ()) -> None:
        super().__init__()
        self.extra_secrets = [s for s in extra_secrets if s and len(s) >= 4]

    def _redact(self, text: str) -> str:
        for secret in self.extra_secrets:
            if secret in text:
                text = text.replace(secret, "[REDACTED]")
        for pattern, replacement in self._PATTERNS:
            text = pattern.sub(replacement, text)
        return text

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self._redact(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    k: self._redact(v) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
            elif isinstance(record.args, tuple):
                record.args = tuple(
                    self._redact(a) if isinstance(a, str) else a
                    for a in record.args
                )
        return True


def configure_logging(level: str = "INFO", secrets_to_redact: Iterable[str] = ()) -> None:
    root_logger = logging.getLogger()
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    root_logger.setLevel(numeric_level)

    if not root_logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)

    redactor = SecretRedactingFilter(secrets_to_redact)
    for handler in root_logger.handlers:
        handler.addFilter(redactor)
