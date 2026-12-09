import { useCallback, useEffect, useRef, useState } from "react";
import { WS_URL } from "../api/config.js";

/**
 * اتصال WebSocket مع /ws/predict
 *
 * - يتصل تلقائياً، ولو انقطع يعيد المحاولة كل ثانيتين.
 * - send(msg): يرسل فريم واحد. ما نرسل الفريم الجاي إلا بعد ما يرد السيرفر على اللي قبله
 *   (عشان ما تتكدس الرسائل لو السيرفر أبطأ من الكاميرا).
 * - onMessage: دالة تنادى مع كل رد من السيرفر.
 *
 * status: "connecting" | "open" | "closed"
 */
export function useSignSocket(onMessage) {
  const [status, setStatus] = useState("connecting");
  const wsRef = useRef(null);
  const waitingRef = useRef(false); // هل ننتظر رد على آخر فريم؟
  const sentAtRef = useRef(0);
  const onMessageRef = useRef(onMessage);
  onMessageRef.current = onMessage;

  useEffect(() => {
    let stopped = false;
    let retryTimer = null;

    function connect() {
      setStatus("connecting");
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        waitingRef.current = false;
        setStatus("open");
      };
      ws.onmessage = (event) => {
        waitingRef.current = false;
        try {
          onMessageRef.current?.(JSON.parse(event.data));
        } catch {
          /* رسالة مو JSON: نتجاهلها */
        }
      };
      ws.onclose = () => {
        if (stopped) return;
        setStatus("closed");
        retryTimer = setTimeout(connect, 2000);
      };
      ws.onerror = () => ws.close();
    }

    connect();
    return () => {
      stopped = true;
      clearTimeout(retryTimer);
      wsRef.current?.close();
    };
  }, []);

  // يرسل فريم كاميرا. يرجع false لو ما أرسل (السيرفر مشغول أو مقطوع).
  const send = useCallback((msg) => {
    const ws = wsRef.current;
    if (!ws || ws.readyState !== WebSocket.OPEN) return false;
    // لو ننتظر رد من أكثر من ثانية، نعتبره ضاع ونكمل
    if (waitingRef.current && performance.now() - sentAtRef.current < 1000) return false;
    ws.send(JSON.stringify(msg));
    waitingRef.current = true;
    sentAtRef.current = performance.now();
    return true;
  }, []);

  // رسائل التحكم (مثل reset) ترسل دايماً
  const sendControl = useCallback((msg) => {
    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(msg));
  }, []);

  return { status, send, sendControl };
}
