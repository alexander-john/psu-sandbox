import abc
import logging
import time
import warnings
from typing import Any, Dict, Optional, Tuple

Unused = Optional[Dict[str, Any]]
Response = Tuple[str, Unused]

logger = logging.getLogger(__name__)


class Instrument(abc.ABC):
    wait_timeout = 3.0
    wait_poll = 0.1

    @abc.abstractmethod
    def _open(self, **kwargs: Any) -> Unused:
        ...

    @abc.abstractmethod
    def _close(self, **kwargs: Any) -> Unused:
        ...

    @abc.abstractmethod
    def _read(self, **kwargs: Any) -> Response:
        ...

    @abc.abstractmethod
    def _write(self, command: str, **kwargs: Any) -> Unused:
        ...

    def open(self, **kwargs: Any) -> "Instrument":
        unused = self._open(**kwargs)
        if unused:
            warnings.warn(f"Unused parameters: {unused}", stacklevel=2)
        return self

    def close(self, **kwargs: Any) -> None:
        unused = self._close(**kwargs)
        if unused:
            warnings.warn(f"Unused parameters: {unused}", stacklevel=2)

    def read(self, **kwargs: Any) -> str:
        response, unused = self._read(**kwargs)
        if unused:
            warnings.warn(f"Unused parameters: {unused}", stacklevel=2)
        return response

    def write(self, command: str, **kwargs: Any) -> None:
        unused = self._write(command, **kwargs)
        if unused:
            warnings.warn(f"Unused parameters: {unused}", stacklevel=2)

    def query(
        self,
        command: str,
        write_kwargs: Optional[Dict[Any, Any]] = None,
        read_kwargs: Optional[Dict[Any, Any]] = None,
    ) -> str:
        self.write(command, **(write_kwargs or {}))
        return self.read(**(read_kwargs or {}))

    def wait(self, timeout: Optional[float] = None, poll: Optional[float] = None) -> None:
        if timeout is None:
            timeout = self.wait_timeout
        if poll is None:
            poll = self.wait_poll
        end = time.time() + timeout
        while time.time() <= end:
            time.sleep(poll)
