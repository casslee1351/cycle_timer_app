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