"""Route the weatheril dependency's Loguru output into Home Assistant logging.

Adapted from GuyKh/ims-custom-component
(https://github.com/GuyKh/ims-custom-component), based on @liads' work there,
used under the MIT License below. Changes in this project are distributed
under this project's license.

----------------------------------------------------------------------------
MIT License

Copyright (c) 2023 Tomer Klein

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
----------------------------------------------------------------------------
"""
from copy import copy
import logging

from loguru import logger as loguru_logger

_WEATHERIL_LOGGER_PREFIX = "weatheril"
_LOGURU_LOGGER_PREFIX = "loguru"
_LOGURU_DEFAULT_SINK_ID = 0

# To re-enable debugging add in configuration.yaml:
#   logger:
#     logs:
#       custom_components.ims_weathercloud.weatheril: debug
_DEFAULT_DEPENDENCY_LEVEL = logging.CRITICAL

_loguru_sink_id: int | None = None
_active_entry_ids: set[str] = set()


class _DependencyLoggingHandler(logging.Handler):
    """Forward weatheril Loguru records into Home Assistant logging."""

    def emit(self, record: logging.LogRecord) -> None:
        if record.name.startswith(_LOGURU_LOGGER_PREFIX):
            return
        target_logger_name = f"{__package__}.{record.name}"
        target_logger = logging.getLogger(target_logger_name)
        if target_logger.isEnabledFor(record.levelno):
            forward_record = copy(record)
            forward_record.name = target_logger_name
            target_logger.handle(forward_record)


def setup_dependency_logging(entry_id: str) -> None:
    """Idempotently route Loguru logs for weatheril to standard logging."""
    global _loguru_sink_id

    _active_entry_ids.add(entry_id)

    try:
        if _loguru_sink_id is not None:
            return

        try:
            # Remove Loguru's process-wide default console sink so dependency
            # logs do not bypass Home Assistant logging.
            loguru_logger.remove(_LOGURU_DEFAULT_SINK_ID)
        except ValueError:
            pass

        _loguru_sink_id = loguru_logger.add(
            _DependencyLoggingHandler(),
            filter=_WEATHERIL_LOGGER_PREFIX,
            level=0,
            format="{message}",
        )

        # Quiet weatheril's own error by default.
        logging.getLogger(
            f"{__package__}.{_WEATHERIL_LOGGER_PREFIX}"
        ).setLevel(_DEFAULT_DEPENDENCY_LEVEL)
    except Exception:
        _active_entry_ids.discard(entry_id)
        if not _active_entry_ids:
            _remove_loguru_sink()
        raise


def remove_dependency_logging(entry_id: str) -> None:
    """Release dependency logging for a config entry."""
    _active_entry_ids.discard(entry_id)
    if _active_entry_ids:
        return
    _remove_loguru_sink()


def _remove_loguru_sink() -> None:
    """Tear down the Loguru sink to avoid leaking on integration unload."""
    global _loguru_sink_id
    if _loguru_sink_id is not None:
        try:
            loguru_logger.remove(_loguru_sink_id)
        except ValueError:
            pass
        _loguru_sink_id = None
