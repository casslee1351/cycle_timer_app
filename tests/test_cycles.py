from app.config import settings

def test_create_cycle(make_cycle):
    cycle = make_cycle("Welding Station 1")
    assert cycle["station_name"] == "Welding Station 1"
    assert cycle["end_time"] is None

def test_get_cycle_returns_404_when_missing(client, auth_headers):
    res = client.get("/cycles/9999", headers=auth_headers)
    assert res.status_code == 404

def test_list_cycles_can_filter_by_station(client, auth_headers, make_cycle):
    make_cycle("Station A")
    make_cycle("Station A")
    make_cycle("Station B")

    all_cycles = client.get("/cycles/", headers=auth_headers).json()
    only_a = client.get("/cycles/?station_name=Station A", headers=auth_headers).json()

    assert len(all_cycles) == 3
    assert len(only_a) == 2
    assert all(c["station_name"] == "Station A" for c in only_a)


def test_patch_updates_notes(client, auth_headers, make_cycle):
    cycle = make_cycle()
    res = client.patch(
        f"/cycles/{cycle['id']}", json={"notes": "material delay"}, headers=auth_headers
    )
    assert res.status_code == 200
    assert res.json()["notes"] == "material delay"


def test_patch_sets_end_time(client, auth_headers, make_cycle):
    cycle = make_cycle()
    res = client.patch(
        f"/cycles/{cycle['id']}",
        json={"end_time": "2030-01-01T00:00:00"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["end_time"] is not None
    
def test_open_cycle_returns_the_running_cycle(client, auth_headers, make_cycle):
    cycle = make_cycle("Station A")
    res = client.get("/cycles/open", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["id"] == cycle["id"]
    
def test_open_cycle_is_null_when_nothing_is_open(client, auth_headers):
    res = client.get("/cycles/open", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() is None
    
def test_open_cycle_is_null_after_the_cycle_ends(client, auth_headers, make_cycle):
    cycle = make_cycle("Station A")
    client.patch(
        f"/cycles/{cycle['id']}",
        json={"end_time": "2030-01-01T00:00:00"},
        headers=auth_headers,
    )
    res = client.get("/cycles/open", headers=auth_headers)
    assert res.json() is None
    
def test_list_cycles_respects_limit_and_offset(client, auth_headers, make_cycle):
    for name in ["A", "B", "C"]:
        make_cycle(name)  # match your fixture's real signature

    page1 = client.get("/cycles/?limit=2", headers=auth_headers)
    assert len(page1.json()) == 2

    page2 = client.get("/cycles/?limit=2&offset=2", headers=auth_headers)
    assert len(page2.json()) == 1


def test_list_cycles_rejects_oversized_limit(client, auth_headers):
    res = client.get("/cycles/?limit=1000", headers=auth_headers)
    assert res.status_code == 422


def test_create_cycle_rejects_huge_station_name(client, auth_headers):
    res = client.post("/cycles/", json={"station_name": "x" * 101}, headers=auth_headers)
    assert res.status_code == 422


def test_register_rejects_short_password(client):
    res = client.post(
        "/register",
        json={"username": "alice", "password": "short", "invite_code": settings.registration_code},
    )
    assert res.status_code == 422