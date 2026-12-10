"use client";

// Error boundary for (app) pages (#5): in-app tone (like not-found.js),
// retry via reset(). The raw error is never shown to the user.
export default function ErrorPage({ reset }) {
  return (
    <div className="grid place-items-center px-4 py-16 text-center">
      <div className="space-y-3">
        <p className="text-sm text-muted">Что-то пошло не так</p>
        <h1 className="display text-3xl">Не получилось загрузить страницу. Диван всё ещё на месте.</h1>
        <p className="text-sm text-muted">
          Попробуйте ещё раз — если не выйдет, зайдите чуть позже.
        </p>
        <button
          type="button"
          onClick={() => reset()}
          className="inline-block rounded-2xl bg-fill px-4 py-2 text-white"
        >
          Попробовать снова
        </button>
      </div>
    </div>
  );
}
