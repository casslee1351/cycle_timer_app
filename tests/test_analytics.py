from datetime import datetime, timedelta

import pytest


def parse_time(value: str) -> datetime:
    # Python 3.10 cannot read a trailing "Z", so convert it first.
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def test_average_by_station_ignores_unfinished_cycles(client, auth_headers, make_cycle):
    for seconds in (100, 300):
        cycle = make_cycle("Station A")
        end = parse_time(cycle["start_time"]) + timedelta(seconds=seconds)
        client.patch(
            f"/cycles/{cycle['id']}",
            json={"end_time": end.isoformat()},
            headers=auth_headers,
        )

    make_cycle("Station A")  # never stopped, so it must be excluded

    res = client.get("/cycles/analytics/average-by-station", headers=auth_headers)
    assert res.status_code == 200
    rows = res.json()

    assert len(rows) == 1
    assert rows[0]["station_name"] == "Station A"
    assert rows[0]["completed_cycle_count"] == 2
    assert rows[0]["average_cycle_seconds"] == pytest.approx(200, abs=0.01)