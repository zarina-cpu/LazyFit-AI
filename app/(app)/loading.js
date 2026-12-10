export default function Loading() {
  return (
    <div className="space-y-6" aria-busy="true" aria-label="Загрузка">
      <div className="space-y-3">
        <div className="h-4 w-32 animate-pulse rounded-full bg-bg-2" />
        <div className="h-10 w-3/4 animate-pulse rounded-2xl bg-bg-2" />
      </div>
      <div className="grid gap-3 sm:grid-cols-3">
        {[0, 1, 2].map((item) => (
          <div key={item} className="card h-28 animate-pulse rounded-3xl" />
        ))}
      </div>
      <div className="card h-48 animate-pulse rounded-4xl" />
    </div>
  );
}
