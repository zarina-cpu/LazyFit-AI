const API_URL = process.env.FASTAPI_URL || "http://127.0.0.1:8000";
const REQUEST_TIMEOUT_MS = 60000;

export async function proxyToFastApi(request, path, { userId, method } = {}) {
  const verb = method || request.method;
  const headers = new Headers();
  headers.set("X-Internal-Secret", process.env.AUTH_SECRET || "");
  if (userId) headers.set("X-User-Id", userId);

  const contentType = request.headers.get("content-type") || "";
  let body;
  if (verb !== "GET" && verb !== "HEAD") {
    if (contentType.includes("multipart/form-data")) {
      body = await request.formData();
    } else {
      body = await request.arrayBuffer();
      if (contentType) headers.set("Content-Type", contentType);
    }
  }

  // Бэкенд на free-плане Render просыпается около минуты: ждём не дольше таймаута и не отдаём пустой 500.
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method: verb,
      headers,
      body,
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });
  } catch {
    return { status: 503, data: { error: "Сервер просыпается, повторите через минуту" } };
  }
  const data = await response.json().catch(() => ({ error: "Пустой ответ бэкенда" }));
  return { status: response.status, data };
}
