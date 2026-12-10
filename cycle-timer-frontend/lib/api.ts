const API_URL = process.env.NEXT_PUBLIC_API_URL;

export async function login(username: string, password: string): Promise<string> {
    const body = new URLSearchParams({ username, password });

    const res = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body,
    });

    if (res.status === 401) {
        throw new Error("Incorrect username or password");
    }
    if (!res.ok) {
        throw new Error(`Login failed (status ${res.status})`);
    }

    const data = await res.json();
    return data.access_token;
}

export type Cycle = {
    id: number;
    station_name: string;
    start_time: string;
    end_time: string | null;
    notes: string | null;
};

function authHeaders(): HeadersInit {
    const token = localStorage.getItem("token");
    return {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
    };
}

async function handle<T>(res: Response): Promise<T> {
    if (res.status === 401) {
        localStorage.removeItem("token");
        window.location.href = "/login";
        throw new Error("Session expired");
    }
    if (!res.ok) {
        throw new Error(`Request failed (status ${res.status})`);
    }
    return res.json();
}

export async function startCycle(stationName: string): Promise<Cycle> {
    const res = await fetch(`${API_URL}/cycles/`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
            station_name: stationName,
            start_time: new Date().toISOString(),
        }),
    });
    return handle<Cycle>(res);
}

export async function stopCycle(id: number): Promise<Cycle> {
    const res = await fetch(`${API_URL}/cycles/${id}`, {
        method: "PATCH",
        headers: authHeaders(),
        body: JSON.stringify({ end_time: new Date().toISOString() }),
    });
    return handle<Cycle>(res);
}

export async function updateNotes(id: number, notes: string): Promise<Cycle> {
    const res = await fetch(`${API_URL}/cycles/${id}`, {
        method: "PATCH",
        headers: authHeaders(),
        body: JSON.stringify({ notes }),
    });
    return handle<Cycle>(res);
}

export type Lap = {
    id: number;
    cycle_id: number;
    recorded_at: string;
    note: string | null;
    lap_number: number;
    elapsed_since_previous_seconds: number;
};

export async function createLap(cycleId: number, note: string): Promise<Lap> {
    const res = await fetch(`${API_URL}/cycles/${cycleId}/laps`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({ note: note || null }),
    });
    return handle<Lap>(res);
}

export async function listLaps(cycleId: number): Promise<Lap[]> {
    const res = await fetch(`${API_URL}/cycles/${cycleId}/laps`, {
        headers: authHeaders(),
    });
    return handle<Lap[]>(res);
}

export async function getOpenCycle(): Promise<Cycle | null> {
    const res = await fetch(`${API_URL}/cycles/open`, { headers: authHeaders() });
    return handle<Cycle | null>(res);
}