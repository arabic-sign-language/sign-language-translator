import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// إعدادات Vite: نشغّل React، والسيرفر على البورت 5173 (نفس البورت المسموح في CORS بالباك إند)
export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
