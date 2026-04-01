import socket
import time
from typing import Any, Dict, Optional, Set, Tuple

from labcore.hats.instrument import Response, Unused
from labcore.power_supply.power_supply import PowerSupply

_ENCODING = "latin_1"
_DIGITS = set(".0123456789")


class KoradUDP(PowerSupply):
    CMD_STATUS_QUERY = "STATUS?"
    CMD_OUTPUT_ON = "OUT:1"
    CMD_OUTPUT_OFF = "OUT:0"
    CMD_ISET_QUERY = "ISET?"
    CMD_ISET_SET_PREFIX = "ISET:"
    CMD_IOUT_QUERY = "IOUT?"
    CMD_VSET_QUERY = "VSET?"
    CMD_VSET_SET_PREFIX = "VSET:"
    CMD_VOUT_QUERY = "VOUT?"

    wait_timeout = 3.0
    wait_poll = 0.1
    read_timeout = 1.0
    read_poll = 0.05
    read_delay = 0.05

    def __init__(self, sock: socket.socket, address: Tuple[str, int]):
        self.sock = sock
        self.address = address
        super().__init__()

    @classmethod
    def from_udp(
        cls,
        ip: str,
        port: int = 18190,
        local_port: int | None = None,
        timeout: float | None = None,
    ) -> "KoradUDP":
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        bind_port = 0 if local_port is None else int(local_port)
        sock.bind(("", bind_port))
        sock.settimeout(timeout if timeout is not None else cls.read_timeout)
        return cls(sock=sock, address=(ip, port))

    @staticmethod
    def _single_channel_check(channel: Optional[int]) -> None:
        if channel is not None and int(channel) != 1:
            raise ValueError("Single channel only")

    def _open(self, **kwargs: Any) -> Unused:
        return kwargs

    def _close(self, **kwargs: Any) -> Unused:
        self.sock.close()
        return kwargs

    def _write(self, command: str, **kwargs: Any) -> Unused:
        self.sock.sendto(f"{command}\r".encode(_ENCODING), self.address)
        return kwargs

    def _read(
        self,
        size: int = 1,
        valid: Optional[Set[str]] = None,
        timeout: Optional[float] = None,
        poll: Optional[float] = None,
        delay: Optional[float] = None,
        **kwargs: Any,
    ) -> Response:
        timeout = self.read_timeout if timeout is None else timeout
        poll = self.read_poll if poll is None else poll
        delay = self.read_delay if delay is None else delay

        end = time.time() + timeout
        time.sleep(delay)
        buff: list[str] = []
        while True:
            try:
                data, _ = self.sock.recvfrom(1024)
                got = data.decode(_ENCODING)
            except socket.timeout:
                got = ""
            if valid:
                buff.extend([c for c in got if c in valid])
            else:
                buff.extend(list(got))
            if len(buff) >= size:
                break
            if time.time() > end:
                raise TimeoutError(f"Read timeout after {timeout}s")
            time.sleep(poll)
        return "".join(buff[:size]), kwargs

    @classmethod
    def i_max(cls) -> float:
        return 5.0

    @classmethod
    def v_max(cls) -> float:
        return 30.0

    def output_on(self) -> None:
        self.write(self.CMD_OUTPUT_ON)

    def output_off(self) -> None:
        self.write(self.CMD_OUTPUT_OFF)

    def i_measure(self, channel: Optional[int] = None) -> float:
        self._single_channel_check(channel)
        return float(self._get_reliably(self.CMD_IOUT_QUERY, 5, _DIGITS))

    def i_get(self, channel: Optional[int] = None) -> float:
        self._single_channel_check(channel)
        return float(self._get_reliably(self.CMD_ISET_QUERY, 5, _DIGITS))

    def i_set(self, amps: float = 0.0, channel: Optional[int] = None) -> None:
        self._single_channel_check(channel)
        self._i_check(amps)
        amps_str = f"{amps:5.3f}"[-5:]
        self._set_reliably(
            command_set=f"{self.CMD_ISET_SET_PREFIX}{amps_str}",
            command_get=self.CMD_ISET_QUERY,
            size=5,
            expected=amps_str,
            valid=_DIGITS,
        )

    def v_measure(self, channel: Optional[int] = None) -> float:
        self._single_channel_check(channel)
        return float(self._get_reliably(self.CMD_VOUT_QUERY, 5, _DIGITS))

    def v_get(self, channel: Optional[int] = None) -> float:
        self._single_channel_check(channel)
        return float(self._get_reliably(self.CMD_VSET_QUERY, 5, _DIGITS))

    def v_set(self, volts: float = 0.0, channel: Optional[int] = None) -> None:
        self._single_channel_check(channel)
        self._v_check(volts)
        volts_str = f"{volts:05.2f}"[-5:]
        self._set_reliably(
            command_set=f"{self.CMD_VSET_SET_PREFIX}{volts_str}",
            command_get=self.CMD_VSET_QUERY,
            size=5,
            expected=volts_str,
            valid=_DIGITS,
        )

    def _get_reliably(
        self,
        command: str,
        size: int,
        valid: Optional[Set[str]] = None,
        timeout: Optional[float] = None,
        poll: Optional[float] = None,
    ) -> str:
        timeout = self.wait_timeout if timeout is None else timeout
        poll = self.wait_poll if poll is None else poll
        end = time.time() + timeout
        while True:
            self.write(command)
            try:
                return self.read(size=size, valid=valid)
            except TimeoutError:
                if time.time() > end:
                    raise
                time.sleep(poll)

    def _set_reliably(
        self,
        command_set: str,
        command_get: str,
        size: int,
        expected: str,
        valid: Optional[Set[str]] = None,
        timeout: Optional[float] = None,
        poll: Optional[float] = None,
    ) -> None:
        timeout = self.wait_timeout if timeout is None else timeout
        poll = self.wait_poll if poll is None else poll
        end = time.time() + timeout
        while True:
            self.write(command_set)
            self.write(command_get)
            try:
                got = self.read(size=size, valid=valid)
            except TimeoutError:
                got = ""
            if got and self._setpoint_matches(expected, got):
                return
            if time.time() > end:
                raise TimeoutError(f"Set timeout expected={expected} got={got}")
            time.sleep(poll)

    @staticmethod
    def _setpoint_matches(expected: str, got: str) -> bool:
        if got == expected:
            return True
        try:
            expected_v = float(expected)
            got_v = float(got)
        except ValueError:
            return False

        decimals = len(got.split(".", 1)[1]) if "." in got else 0
        tolerance = (0.5 * (10 ** (-decimals))) + 1e-9
        return abs(expected_v - got_v) <= tolerance

    def status_get(self) -> Dict[str, Any]:
        self.write(self.CMD_STATUS_QUERY)
        raw = ord(self.read(size=1))
        return {"raw": raw, "bits": bin(raw), "output": bool((raw >> 1) & 0x01)}
