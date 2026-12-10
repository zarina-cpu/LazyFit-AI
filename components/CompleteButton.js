"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Check } from "lucide-react";

export default function CompleteButton({ exerciseId, date, initialDone = false }) {
  const router = useRouter();
  const [done, setDone] = useState(initialDone);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function toggle() {
    setLoading(true);
    setError("");
    const next = !done;
    try {
      const response = await fetch("/api/log", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ exerciseId, date, done: next }),
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        setError(data.error || "Не получилось сохранить, попробуйте ещё раз");
        return;
      }
      setDone(next);
      router.refresh();
    } catch {
      setError("Не получилось сохранить, попробуйте ещё раз");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col items-start gap-1">
      <button
        type="button"
        onClick={toggle}
        disabled={loading}
        className={`inline-flex items-center gap-2 rounded-2xl px-3 py-2 text-sm ${
          done ? "bg-fill text-white" : "border border-line bg-card"
        }`}
      >
        <Check size={16} />
        {done ? "Сделано, можно лежать" : "Отметить подход"}
      </button>
      {error ? <p className="text-xs text-terra">{error}</p> : null}
    </div>
  );
}
