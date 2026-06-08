"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { clearToken, isAuthenticated } from "@/lib/auth";
import { api } from "@/lib/api";

interface WeekSummary {
  id: string;
  week_start: string;
  total_tss: number | null;
  total_hours: number | null;
  ctl: number | null;
  atl: number | null;
  tsb: number | null;
  activity_count: number;
}

export default function DashboardPage() {
  const router = useRouter();
  const [weeks, setWeeks] = useState<WeekSummary[]>([]);
  const [error, setError] = useState("");
  const [syncing, setSyncing] = useState(false);
  const [syncResult, setSyncResult] = useState<string | null>(null);
  const [backendOnline, setBackendOnline] = useState(false);

  const loadWeeks = useCallback(async () => {
    try {
      const data = await api.get<WeekSummary[]>("/api/training/weeks");
      setWeeks(data);
      setBackendOnline(true);
    } catch {
      setBackendOnline(false);
      setError("Backend unreachable");
    }
  }, []);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }
    loadWeeks();
  }, [router, loadWeeks]);

  async function handleSync() {
    setSyncing(true);
    setSyncResult(null);
    try {
      const res = await api.post<{
        week_start: string;
        activities: number;
        total_tss: number;
        total_hours: number;
        ctl: number;
        atl: number;
        tsb: number;
      }>("/api/training/sync", {});
      setSyncResult(
        `Week ${res.week_start}: ${res.activities} activities, ${res.total_tss} TSS, ${res.total_hours}h (CTL ${res.ctl} / ATL ${res.atl} / TSB ${res.tsb})`
      );
      loadWeeks();
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Sync failed";
      setSyncResult(`Error: ${msg}`);
    } finally {
      setSyncing(false);
    }
  }

  function handleLogout() {
    clearToken();
    router.push("/login");
  }

  return (
    <div className="flex flex-1 flex-col">
      <header className="flex items-center justify-between border-b border-zinc-200 px-6 py-4 dark:border-zinc-800">
        <div className="flex items-center gap-3">
          <h1 className="text-lg font-semibold text-zinc-900 dark:text-white">
            AI Cycling Coach
          </h1>
          <span
            className={`inline-block h-2 w-2 rounded-full ${
              backendOnline ? "bg-green-500" : "bg-red-500"
            }`}
            title={backendOnline ? "Backend online" : "Backend offline"}
          />
        </div>
        <button
          onClick={handleLogout}
          className="text-sm text-zinc-600 hover:text-zinc-900 dark:text-zinc-400 dark:hover:text-white"
        >
          Sign out
        </button>
      </header>

      <main className="flex-1 overflow-y-auto p-6">
        <div className="mx-auto max-w-3xl space-y-8">
          {/* Sync section */}
          <section>
            <div className="flex items-center gap-4">
              <button
                onClick={handleSync}
                disabled={syncing}
                className="rounded-lg bg-zinc-900 px-5 py-2 text-sm font-semibold text-white hover:bg-zinc-700 disabled:opacity-50 dark:bg-white dark:text-zinc-900 dark:hover:bg-zinc-200"
              >
                {syncing ? "Syncing..." : "Sync latest week"}
              </button>
            </div>
            {syncResult && (
              <p
                className={`mt-3 text-sm ${
                  syncResult.startsWith("Error")
                    ? "text-red-600 dark:text-red-400"
                    : "text-green-700 dark:text-green-300"
                }`}
              >
                {syncResult}
              </p>
            )}
          </section>

          {/* Training weeks list */}
          <section>
            <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-zinc-500 dark:text-zinc-400">
              Training weeks
            </h2>
            {error && !weeks.length && (
              <p className="text-sm text-red-600 dark:text-red-400">
                {error} — make sure the backend is running
              </p>
            )}
            {weeks.length === 0 && !error && (
              <p className="text-sm text-zinc-500">
                No training weeks yet. Click &ldquo;Sync latest week&rdquo; to
                pull data from Intervals.ICU.
              </p>
            )}
            <div className="space-y-3">
              {weeks.map((w) => (
                <div
                  key={w.id}
                  className="rounded-lg border border-zinc-200 p-4 dark:border-zinc-800"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-medium text-zinc-900 dark:text-white">
                      {w.week_start}
                    </span>
                    <span className="text-sm text-zinc-500">
                      {w.activity_count} activities
                    </span>
                  </div>
                  <div className="mt-2 grid grid-cols-4 gap-4 text-sm">
                    <div>
                      <span className="text-zinc-500">TSS</span>
                      <p className="font-semibold text-zinc-900 dark:text-white">
                        {w.total_tss ?? "—"}
                      </p>
                    </div>
                    <div>
                      <span className="text-zinc-500">Hours</span>
                      <p className="font-semibold text-zinc-900 dark:text-white">
                        {w.total_hours ? `${w.total_hours}h` : "—"}
                      </p>
                    </div>
                    <div>
                      <span className="text-zinc-500">CTL</span>
                      <p className="font-semibold text-zinc-900 dark:text-white">
                        {w.ctl ?? "—"}
                      </p>
                    </div>
                    <div>
                      <span className="text-zinc-500">TSB</span>
                      <p
                        className={`font-semibold ${
                          w.tsb !== null && w.tsb < -20
                            ? "text-red-600 dark:text-red-400"
                            : w.tsb !== null && w.tsb < -10
                            ? "text-amber-600 dark:text-amber-400"
                            : "text-zinc-900 dark:text-white"
                        }`}
                      >
                        {w.tsb ?? "—"}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
