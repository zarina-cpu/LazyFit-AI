"use client";

export default function AppError({ reset }) {
  return (
    <div className="grid min-h-[50dvh] place-items-center px-4 text-center">
      <div className="space-y-3">
        <p className="text-sm text-muted">Что-то пошло не так</p>
        <h1 className="display text-3xl">Диван на месте, а страница не загрузилась.</h1>
        <p className="text-sm text-muted">Скорее всего, сервер ещё просыпается. Попробуйте ещё раз.</p>
        <button type="button" onClick={() => reset()} className="rounded-2xl bg-fill px-4 py-2 text-white">
          Попробовать снова
        </button>
      </div>
    </div>
  );
}
