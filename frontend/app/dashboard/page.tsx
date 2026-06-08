"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { clearToken, isAuthenticated } from "@/lib/auth";
import { api } from "@/lib/api";

export default function DashboardPage() {
  const router = useRouter();
  const [health, setHealth] = useState<string>("");
  const [error, setError] = useState<string>("");

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    api
      .health()
      .then((data) => setHealth(`${data.service} — ${data.status}`))
      .catch((err) => setError(err.message));
  }, [router]);

  function handleLogout() {
    clearToken();
    router.push("/login");
  }

  return (
    <div className="flex flex-1 flex-col">
      <header className="flex items-center justify-between border-b border-zinc-200 px-6 py-4 dark:border-zinc-800">
        <h1 className="text-lg font-semibold text-zinc-900 dark:text-white">
          Dashboard
        </h1>
        <button
          onClick={handleLogout}
          className="text-sm text-zinc-600 hover:text-zinc-900 dark:text-zinc-400 dark:hover:text-white"
        >
          Sign out
        </button>
      </header>
      <main className="flex flex-1 flex-col items-center justify-center p-6">
        {error && (
          <p className="text-sm text-red-600 dark:text-red-400">
            Backend error: {error}
          </p>
        )}
        {health && (
          <div className="rounded-lg border border-green-200 bg-green-50 px-6 py-4 text-sm text-green-800 dark:border-green-800 dark:bg-green-950 dark:text-green-200">
            Connected to backend — {health}
          </div>
        )}
        {!health && !error && (
          <p className="text-sm text-zinc-500">Connecting to backend...</p>
        )}
      </main>
    </div>
  );
}
