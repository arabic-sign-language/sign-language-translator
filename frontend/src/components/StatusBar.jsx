/**
 * شريط الحالة: السيرفر، الاتصال المباشر (WebSocket)، المودلات، MediaPipe
 */
function Dot({ ok, warn, label }) {
  const cls = ok ? "ok" : warn ? "warn" : "bad";
  return (
    <span className={`status-item ${cls}`}>
      <span className="dot" />
      {label}
    </span>
  );
}

export default function StatusBar({ online, health, socketStatus, mediapipe }) {
  return (
    <div className="status-bar">
      <Dot ok={online} label={online ? "السيرفر شغال" : "السيرفر مو شغال"} />
      <Dot
        ok={socketStatus === "open"}
        warn={socketStatus === "connecting"}
        label={socketStatus === "open" ? "متصل" : socketStatus === "connecting" ? "يتصل…" : "منقطع"}
      />
      <Dot ok={health?.letters_model} label="مودل الحروف" />
      <Dot ok={health?.words_model} label="مودل الكلمات" />
      <Dot ok={mediapipe === "ready"} warn={mediapipe === "loading"} label="MediaPipe" />
    </div>
  );
}
