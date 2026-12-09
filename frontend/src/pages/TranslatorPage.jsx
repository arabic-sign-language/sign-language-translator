import { useCallback, useEffect, useRef, useState } from "react";
import CameraView from "../components/CameraView.jsx";
import ModeToggle from "../components/ModeToggle.jsx";
import PredictionCard from "../components/PredictionCard.jsx";
import SentenceBox from "../components/SentenceBox.jsx";
import StatusBar from "../components/StatusBar.jsx";
import { useHandLandmarker } from "../hooks/useHandLandmarker.js";
import { useHealth } from "../hooks/useHealth.js";
import { useSignSocket } from "../hooks/useSignSocket.js";

const WORD_WINDOW_MS = 2500; // نفس WORD_WINDOW_SECONDS في backend/app/config.py

export default function TranslatorPage() {
  const [mode, setMode] = useState("letter"); // "letter" | "word"
  const [prediction, setPrediction] = useState(null);
  const [hint, setHint] = useState("ورّونا يدكم قدام الكاميرا");
  const [progress, setProgress] = useState(null);
  const [sentence, setSentence] = useState("");

  const modeRef = useRef(mode);
  modeRef.current = mode;
  const heldLetterRef = useRef(null); // آخر حرف انضاف، عشان ما ينضاف مرة ثانية وهو ثابت
  const collectStartRef = useRef(null); // متى بدينا نجمع فريمات الكلمة

  const { landmarker, loading: mpLoading, error: mpError } = useHandLandmarker();
  const { health, online } = useHealth();

  // ---- ردود السيرفر ----
  const handleMessage = useCallback((msg) => {
    switch (msg.type) {
      case "letter":
        if (modeRef.current !== "letter") return;
        setPrediction(msg);
        setHint(msg.confident ? (msg.stable ? "ثابت ✓" : "اثبتوا شوي…") : "مو متأكد، وضّحوا الإشارة");
        // نضيف الحرف أول ما يصير ثابت، ومرة وحدة بس لين يتغير الحرف أو تختفي اليد
        if (msg.stable && msg.confident && msg.text !== heldLetterRef.current) {
          heldLetterRef.current = msg.text;
          setSentence((s) => s + msg.text);
        }
        break;

      case "no_hand":
        heldLetterRef.current = null;
        setPrediction(null);
        setHint("ورّونا يدكم قدام الكاميرا");
        break;

      case "collecting": {
        if (modeRef.current !== "word") return;
        collectStartRef.current ??= performance.now();
        const elapsed = performance.now() - collectStartRef.current;
        setProgress(Math.min(1, elapsed / WORD_WINDOW_MS));
        setHint(msg.hand_ratio < 0.5 ? "ورّونا يدكم قدام الكاميرا" : "سوّوا الإشارة…");
        break;
      }

      case "word":
        if (modeRef.current !== "word") return;
        setPrediction(msg);
        if (msg.confident) {
          setSentence((s) => (s && !s.endsWith(" ") ? s + " " : s) + msg.text + " ");
          collectStartRef.current = null; // السيرفر بدأ من جديد
          setProgress(0);
          setHint("تمام ✓ جاهز للكلمة الجاية");
        } else {
          setHint("مو متأكد، عيدوا الإشارة");
        }
        break;

      case "error":
        setHint(msg.detail);
        break;

      default:
        break;
    }
  }, []);

  const { status: socketStatus, send, sendControl } = useSignSocket(handleMessage);

  // ---- كل فريم من الكاميرا يروح للسيرفر ----
  const handleResults = useCallback(
    (hands) => send({ mode: modeRef.current, hands }),
    [send]
  );

  // ---- تغيير الوضع: نصفّر كل شي في السيرفر وفي الواجهة ----
  const changeMode = (m) => {
    if (m === mode) return;
    setMode(m);
    sendControl({ type: "reset" });
    setPrediction(null);
    setProgress(m === "word" ? 0 : null);
    heldLetterRef.current = null;
    collectStartRef.current = null;
    setHint(m === "word" ? "سوّوا إشارة الكلمة كاملة (ثانيتين ونص تقريباً)" : "ورّونا يدكم قدام الكاميرا");
  };

  // ---- أزرار النص ----
  const addSpace = () => setSentence((s) => (s.endsWith(" ") || !s ? s : s + " "));
  const deleteLast = () => setSentence((s) => [...s].slice(0, -1).join(""));
  const clearAll = () => {
    setSentence("");
    heldLetterRef.current = null;
  };

  // اختصارات الكيبورد: Space = مسافة، Backspace = حذف
  useEffect(() => {
    const onKey = (e) => {
      if (e.target.closest?.("button, input, textarea")) return;
      if (e.code === "Space") (e.preventDefault(), addSpace());
      if (e.code === "Backspace") (e.preventDefault(), deleteLast());
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const modelMissing =
    online && health && (mode === "letter" ? !health.letters_model : !health.words_model);

  return (
    <div className="page">
      <header>
        <div>
          <h1>مترجم لغة الإشارة العربية</h1>
          <p className="subtitle">سوّوا الإشارة قدام الكاميرا ونترجمها لكم مباشرة</p>
        </div>
        <ModeToggle mode={mode} onChange={changeMode} />
      </header>

      <StatusBar
        online={online}
        health={health}
        socketStatus={socketStatus}
        mediapipe={mpError ? "error" : mpLoading ? "loading" : "ready"}
      />

      {!online && (
        <div className="banner">
          ما قدرنا نوصل للسيرفر. شغلوه من مجلد <code>backend</code> بالأمر{" "}
          <code>uvicorn app.main:app --reload</code>
        </div>
      )}
      {modelMissing && (
        <div className="banner">
          مودل {mode === "letter" ? "الحروف" : "الكلمات"} مو محمّل في السيرفر. دربوه أول (شوفوا README).
        </div>
      )}
      {mpError && <div className="banner">ما قدرنا نحمّل MediaPipe: {mpError}</div>}

      <main>
        <CameraView landmarker={landmarker} landmarkerError={mpError} onResults={handleResults} />
        <aside>
          <PredictionCard
            mode={mode}
            prediction={prediction}
            hint={hint}
            progress={mode === "word" ? progress : null}
          />
          <SentenceBox text={sentence} onSpace={addSpace} onDelete={deleteLast} onClear={clearAll} />
          <p className="tip">
            {mode === "letter"
              ? "الحرف ينضاف لما يثبت. عشان تكررون نفس الحرف، نزّلوا يدكم وارجعوا سووه."
              : "كل كلمة يتعرف عليها السيرفر تنضاف للنص تلقائياً."}
          </p>
        </aside>
      </main>
    </div>
  );
}
