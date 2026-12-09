import { API_URL } from "./config.js";

// GET /health: هل السيرفر شغال؟ وأي مودل محمّل؟
// يرجع {status: "ok", letters_model: true/false, words_model: true/false}
export async function getHealth() {
  const res = await fetch(`${API_URL}/health`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

// GET /models/status: الحروف والكلمات اللي يعرفها كل مودل
export async function getModelsStatus() {
  const res = await fetch(`${API_URL}/models/status`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
