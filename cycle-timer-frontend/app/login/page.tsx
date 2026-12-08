"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { login } from "@/lib/api";

export default function LoginPage() {
    const router = useRouter();
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");

    async function handleSubmit(e: React.FormEvent) {
        e.preventDefault();
        setError("");
        try {
            const token = await login(username, password);
            localStorage.setItem("token", token);
            router.push("/timer");
        } catch (err) {
            console.error(err);
            setError(err instanceof Error ? err.message : "Login failed");
        }
    }

    return (
        <main className="min-h-screen flex items-center justify-center">
            <form onSubmit={handleSubmit} className="w-80 space-y-4">
                <h1 className="text-2xl font-semibold">Cycle Timer</h1>
                <input
                    className="w-full border rounded px-3 py-2"
                    placeholder="Username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                />
                <input
                    className="w-full border rounded px-3 py-2"
                    type="password"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                />
                {error && <p className="text-red-600 text-sm">{error}</p>}
                <button className="w-full rounded bg-black text-white py-2" type="submit">
                    Log in
                </button>
            </form>
        </main>
    );
}