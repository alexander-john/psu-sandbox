from pathlib import Path
from typing import Any

import pytest
import yaml

from labcore.power_supply.korad_udp import KoradUDP

_ROOT = Path(__file__).parent
_ENCODING = "utf-8"


def _station_config_path() -> Path:
    return _ROOT / ".." / "testers" / "psu_sandbox" / "station_config.yaml"


def _test_config_path() -> Path:
    return _ROOT / "test_config.yaml"


def _load_yaml(path: Path) -> dict[str, Any]:
    with open(path, encoding=_ENCODING) as config_file:
        return yaml.safe_load(config_file)


@pytest.fixture(scope="session", autouse=True)
def station_config() -> dict[str, Any]:
    return _load_yaml(_station_config_path())


@pytest.fixture(scope="session", autouse=True)
def test_config() -> dict[str, Any]:
    return _load_yaml(_test_config_path())


@pytest.fixture
def psu(station_config: dict[str, Any], test_config: dict[str, Any]):
    psu_cfg = station_config["psu"]
    timeout = float(test_config.get("probe_timeout_s", 0.3))
    device = KoradUDP.from_udp(
        ip=str(psu_cfg["host"]),
        port=int(psu_cfg.get("port", 18190)),
        local_port=psu_cfg.get("local_port"),
        timeout=timeout,
    )
    try:
        yield device
    finally:
        device.close()
