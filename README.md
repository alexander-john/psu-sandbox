# PSU Sandbox

Tiny sandbox repo that mirrors the architecture:

- `Instrument` base (`open/close/read/write` wrappers)
- `PowerSupply` abstract domain contract
- `KoradUDP` concrete UDP PSU driver

Config layout (same pattern as zhat):

- `tests/test_config.yaml`
- `testers/psu_sandbox/station_config.yaml`

## Quick Start

1. Create and activate a virtual environment.
2. Install pytest:

```bash
pip install pytest
```

3. Run hardware smoke test:

```bash
pytest -q tests/test_korad_udp_hardware_smoke.py
```

4. Run all tests:

```bash
pytest -q
```

The sandbox includes a hardware station config at:

- `testers/psu_sandbox/station_config.yaml`

Run directly against your PSU:

```bash
pytest -q tests/test_korad_udp_hardware_smoke.py
```

Notes:

- Default hardware endpoint is `192.168.1.198:18190` with `local_port: 18190`.
- Update that file if your hardware IP/port differs.
