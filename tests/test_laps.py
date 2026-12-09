def test_laps_are_numbered_in_order(client, auth_headers, make_cycle):
    cycle = make_cycle()
    for note in ("first", "second"):
        res = client.post(
            f"/cycles/{cycle['id']}/laps", json={"note": note}, headers=auth_headers
        )
        assert res.status_code == 200, res.text

    laps = client.get(f"/cycles/{cycle['id']}/laps", headers=auth_headers).json()

    assert [lap["lap_number"] for lap in laps] == [1, 2]
    assert [lap["note"] for lap in laps] == ["first", "second"]
    assert all(lap["elapsed_since_previous_seconds"] >= 0 for lap in laps)


def test_lap_on_missing_cycle_returns_404(client, auth_headers):
    res = client.post("/cycles/9999/laps", json={"note": "x"}, headers=auth_headers)
    assert res.status_code == 404


def test_list_laps_on_missing_cycle_returns_404(client, auth_headers):
    res = client.get("/cycles/9999/laps", headers=auth_headers)
    assert res.status_code == 404