import abc

from labcore.hats.instrument import Instrument


class PowerSupply(Instrument):
    @abc.abstractmethod
    def output_off(self) -> None:
        ...

    @abc.abstractmethod
    def output_on(self) -> None:
        ...

    @classmethod
    def i_min(cls) -> float:
        return 0.0

    @classmethod
    @abc.abstractmethod
    def i_max(cls) -> float:
        ...

    @abc.abstractmethod
    def i_measure(self, channel: int | None = None) -> float:
        ...

    @abc.abstractmethod
    def i_get(self, channel: int | None = None) -> float:
        ...

    @abc.abstractmethod
    def i_set(self, amps: float = 0.0, channel: int | None = None) -> None:
        ...

    def _i_check(self, amps: float) -> None:
        if amps < self.i_min() or amps > self.i_max():
            raise ValueError(f"Current {amps} out of range [{self.i_min()}, {self.i_max()}]")

    @classmethod
    def v_min(cls) -> float:
        return 0.0

    @classmethod
    @abc.abstractmethod
    def v_max(cls) -> float:
        ...

    @abc.abstractmethod
    def v_measure(self, channel: int | None = None) -> float:
        ...

    @abc.abstractmethod
    def v_get(self, channel: int | None = None) -> float:
        ...

    @abc.abstractmethod
    def v_set(self, volts: float = 0.0, channel: int | None = None) -> None:
        ...

    def _v_check(self, volts: float) -> None:
        if volts < self.v_min() or volts > self.v_max():
            raise ValueError(f"Voltage {volts} out of range [{self.v_min()}, {self.v_max()}]")
