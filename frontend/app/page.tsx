import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="flex flex-col flex-1 items-center justify-center bg-gradient-to-b from-zinc-50 to-white dark:from-zinc-950 dark:to-black">
      <main className="flex flex-1 w-full max-w-4xl flex-col items-center justify-center px-6 text-center">
        <h1 className="text-5xl font-bold tracking-tight text-zinc-900 dark:text-white sm:text-6xl">
          Your AI Cycling Coach
        </h1>
        <p className="mt-6 max-w-2xl text-lg leading-8 text-zinc-600 dark:text-zinc-400">
          Plan your training, analyze your weeks, and get personalized coaching
          powered by AI. Built for amateur cyclists who want structure.
        </p>
        <div className="mt-10 flex items-center gap-4">
          <Link
            href="/login"
            className="rounded-full bg-zinc-900 px-8 py-3 text-sm font-semibold text-white shadow-sm hover:bg-zinc-700 dark:bg-white dark:text-zinc-900 dark:hover:bg-zinc-200"
          >
            Get started
          </Link>
          <Link
            href="/login"
            className="rounded-full border border-zinc-300 px-8 py-3 text-sm font-semibold text-zinc-700 hover:bg-zinc-50 dark:border-zinc-700 dark:text-zinc-300 dark:hover:bg-zinc-900"
          >
            Sign in
          </Link>
        </div>
        <div className="mt-16 grid grid-cols-1 gap-8 sm:grid-cols-3">
          <div className="rounded-xl border border-zinc-200 p-6 dark:border-zinc-800">
            <h3 className="font-semibold text-zinc-900 dark:text-white">
              Sync your data
            </h3>
            <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">
              Connect Intervals.ICU to pull your training history automatically.
            </p>
          </div>
          <div className="rounded-xl border border-zinc-200 p-6 dark:border-zinc-800">
            <h3 className="font-semibold text-zinc-900 dark:text-white">
              AI-powered plans
            </h3>
            <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">
              Get weekly training plans tailored to your goals and availability.
            </p>
          </div>
          <div className="rounded-xl border border-zinc-200 p-6 dark:border-zinc-800">
            <h3 className="font-semibold text-zinc-900 dark:text-white">
              Chat with your coach
            </h3>
            <p className="mt-2 text-sm text-zinc-600 dark:text-zinc-400">
              Ask questions, adjust plans, get advice — just like a real coach.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
