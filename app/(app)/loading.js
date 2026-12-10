// Skeleton for (app) pages while server data loads (#5).
// Card-shaped placeholders matching the exercise list layout, so the
// page settles instead of flashing a blank screen.
export default function Loading() {
  return (
    <div className="space-y-6" aria-busy="true" aria-label="Загрузка">
      <div className="relative overflow-hidden rounded-4xl bg-[#3f6f5c] px-5 py-6 sm:px-7">
        <div className="h-4 w-40 rounded-full bg-white/25 animate-pulse" />
        <div className="mt-4 h-9 w-3/4 max-w-lg rounded-2xl bg-white/25 animate-pulse" />
        <div className="mt-3 h-4 w-2/3 max-w-xl rounded-full bg-white/20 animate-pulse" />
      </div>
      <div className="grid gap-4">
        {[0, 1, 2].map((i) => (
          <div key={i} className="card rounded-3xl p-4 sm:p-5">
            <div className="h-3 w-24 rounded-full bg-fill animate-pulse" />
            <div className="mt-3 h-6 w-1/2 rounded-xl bg-fill animate-pulse" />
            <div className="mt-2 h-4 w-3/4 rounded-full bg-fill animate-pulse" />
          </div>
        ))}
      </div>
    </div>
  );
}
