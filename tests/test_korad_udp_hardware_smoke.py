def test_korad_udp_hardware_smoke(psu, station_config, test_config):
    settings = station_config["psu"]["settings"]
    expected_i = float(settings["amps"])
    expected_v = float(settings["volts"])
    i_tol = float(test_config["i_tolerance"])
    v_tol = float(test_config["v_tolerance"])

    psu.i_set(expected_i)
    psu.v_set(expected_v)
    psu.output_on()

    i_set = psu.i_get()
    v_set = psu.v_get()
    status = psu.status_get()

    assert abs(i_set - expected_i) <= i_tol
    assert abs(v_set - expected_v) <= v_tol
    assert status["output"] is True

    psu.output_off()
    assert psu.status_get()["output"] is False
