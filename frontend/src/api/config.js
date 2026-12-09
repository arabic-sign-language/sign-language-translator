// عنوان الباك إند يجي من ملف .env (VITE_API_URL)، ولو مو موجود نستخدم السيرفر المحلي.
export const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

// نفس العنوان بس بـ ws:// بدل http:// (أو wss:// بدل https://)
export const WS_URL = API_URL.replace(/^http/, "ws") + "/ws/predict";
