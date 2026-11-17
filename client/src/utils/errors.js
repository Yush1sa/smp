export function errorText(error) {
  const data = error.response?.data;
  if (data && typeof data === "object") {
    return Object.entries(data)
      .map(([f, msg]) => `${f}: ${Array.isArray(msg) ? msg.join(", ") : msg}`)
      .join("\n");
  }
  return "Не удалось выполнить запрос";
}