"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
    startCycle,
    stopCycle,
    updateNotes,
    createLap,
    listLaps,
    getOpenCycle,
    type Cycle,
    type Lap,
} from "@/lib/api";

const STATIONS = ["Welding Station 1", "Welding Station 2", "Assembly Line 1", "Inspection"];

function formatElapsed(totalSeconds: number): string {
    const h = Math.floor(totalSeconds / 3600);
    const m = Math.floor((totalSeconds % 3600) / 60);
    const s = totalSeconds % 60;
    return [h, m, s].map((n) => String(n).padStart(2, "0")).join(":");
}

function parseServerTime(value: string): number {
    const trimmed = value.replace(/(\.\d{3})\d+/, "$1");
    const hasZone = /Z$|[+-]\d{2}:\d{2}$/.test(trimmed);
    return new Date(hasZone ? trimmed : trimmed + "Z").getTime();
}

export default function TimerPage() {
    const router = useRouter();
    const [station, setStation] = useState(STATIONS[0]);
    const [cycle, setCycle] = useState<Cycle | null>(null);
    const [running, setRunning] = useState(false);
    const [startedAt, setStartedAt] = useState<number | null>(null);
    const [elapsed, setElapsed] = useState(0);
    const [notes, setNotes] = useState("");
    const [laps, setLaps] = useState<Lap[]>([]);
    const [lapNote, setLapNote] = useState("");
    const [message, setMessage] = useState("");

    useEffect(() => {
        if (!localStorage.getItem("token")) {
            router.push("/login");
            return;
        }

        async function restore() {
            try {
                const open = await getOpenCycle();
                if (!open) return;
                const startMs = parseServerTime(open.start_time);
                setCycle(open);
                setStation(open.station_name);
                setNotes(open.notes ?? "");
                setStartedAt(startMs);
                setElapsed(Math.max(0, Math.floor((Date.now() - startMs) / 1000)));
                setRunning(true);
                setLaps(await listLaps(open.id));
            } catch {
                // If this fails, the user can still start a new cycle.
            }
        }

        restore();
    }, [router]);

    // While running, update the clock once per second.
    useEffect(() => {
        if (!running || startedAt === null) return;
        const id = setInterval(() => {
            setElapsed(Math.floor((Date.now() - startedAt) / 1000));
        }, 1000);
        return () => clearInterval(id);
    }, [running, startedAt]);

    async function handleStart() {
        setMessage("");
        try {
            const created = await startCycle(station);
            setCycle(created);
            setNotes("");
            setLaps([]);
            setLapNote("");
            setElapsed(0);
            setStartedAt(Date.now());
            setRunning(true);
        } catch (err) {
            setMessage(err instanceof Error ? err.message : "Could not start cycle");
        }
    }

    async function handleStop() {
        if (!cycle) return;
        setMessage("");
        try {
            const stopped = await stopCycle(cycle.id);
            setCycle(stopped);
            setRunning(false);
            setMessage(`Cycle #${stopped.id} completed`);
        } catch (err) {
            setMessage(err instanceof Error ? err.message : "Could not stop cycle");
        }
    }

    async function handleLap() {
        if (!cycle) return;
        setMessage("");
        try {
            await createLap(cycle.id, lapNote);
            setLaps(await listLaps(cycle.id));
            setLapNote("");
        } catch (err) {
            setMessage(err instanceof Error ? err.message : "Could not record lap");
        }
    }

    async function handleSaveNotes() {
        if (!cycle) return;
        setMessage("");
        try {
            await updateNotes(cycle.id, notes);
            setMessage("Notes saved");
        } catch (err) {
            setMessage(err instanceof Error ? err.message : "Could not save notes");
        }
    }

    function handleLogout() {
        localStorage.removeItem("token");
        router.push("/login");
    }

    return (
        <main className="min-h-screen flex items-center justify-center">
            <div className="w-96 space-y-4 py-8">
                <div className="flex justify-between items-center">
                    <h1 className="text-2xl font-semibold">Cycle Timer</h1>
                    <button onClick={handleLogout} className="text-sm underline">
                        Log out
                    </button>
                </div>

                <select
                    className="w-full border rounded px-3 py-2"
                    value={station}
                    onChange={(e) => setStation(e.target.value)}
                    disabled={running}
                >
                    {STATIONS.map((s) => (
                        <option key={s} value={s}>
                            {s}
                        </option>
                    ))}
                </select>

                <div className="text-6xl font-mono text-center py-4">{formatElapsed(elapsed)}</div>

                <div className="flex gap-3">
                    <button
                        onClick={handleStart}
                        disabled={running}
                        className="flex-1 rounded bg-green-600 text-white py-2 disabled:opacity-40"
                    >
                        Start
                    </button>
                    <button
                        onClick={handleStop}
                        disabled={!running}
                        className="flex-1 rounded bg-red-600 text-white py-2 disabled:opacity-40"
                    >
                        Stop
                    </button>
                </div>

                <div className="flex gap-2">
                    <input
                        className="flex-1 border rounded px-3 py-2"
                        placeholder="Lap note (optional)"
                        value={lapNote}
                        onChange={(e) => setLapNote(e.target.value)}
                        disabled={!running}
                    />
                    <button
                        onClick={handleLap}
                        disabled={!running}
                        className="rounded bg-blue-600 text-white px-4 py-2 disabled:opacity-40"
                    >
                        Lap
                    </button>
                </div>

                {laps.length > 0 && (
                    <ul className="border rounded divide-y max-h-48 overflow-y-auto">
                        {laps.map((lap) => (
                            <li key={lap.id} className="flex justify-between px-3 py-2 text-sm">
                                <span>
                                    Lap {lap.lap_number}
                                    {lap.note ? ` – ${lap.note}` : ""}
                                </span>
                                <span className="font-mono">
                                    {formatElapsed(Math.round(lap.elapsed_since_previous_seconds))}
                                </span>
                            </li>
                        ))}
                    </ul>
                )}

                <textarea
                    className="w-full border rounded px-3 py-2"
                    rows={3}
                    placeholder="Notes for this cycle"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    disabled={!cycle}
                />
                <button
                    onClick={handleSaveNotes}
                    disabled={!cycle}
                    className="w-full rounded border py-2 disabled:opacity-40"
                >
                    Save notes
                </button>

                {message && <p className="text-sm text-center">{message}</p>}
            </div>
        </main>
    );
}