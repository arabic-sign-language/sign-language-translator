import { useCallback, useEffect, useRef, useState } from "react";
import { getModelsStatus } from "../api/client.js";
import Background from "../components/Background.jsx";
import CameraView from "../components/CameraView.jsx";
import ModeToggle from "../components/ModeToggle.jsx";
import PredictionCard from "../components/PredictionCard.jsx";
import SentenceBox from "../components/SentenceBox.jsx";
import Header from "../components/Header.jsx";
import { BulbIcon, MicIcon, RefreshIcon } from "../components/Icons.jsx";
import { AboutPage, LearnPage } from "../components/InfoPages.jsx";
import StatusBar from "../components/StatusBar.jsx";
import { useHandLandmarker } from "../hooks/useHandLandmarker.js";
import { useHealth } from "../hooks/useHealth.js";
import { useSignSocket } from "../hooks/useSignSocket.js";

const WORD_WINDOW_MS = 2500; // نفس WORD_WINDOW_SECONDS في backend/app/config.py

// نطق نص بالعربي باستخدام صوت المتصفح
function speak(text) {
  if (!text?.trim() || !window.speechSynthesis) return;
  const u = new SpeechSynthesisUtterance(text);
  u.lang = "ar-SA";
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(u);
}

export default function TranslatorPage() {
  const [mode, setMode] = useState("letter"); // "letter" | "word"
  const [prediction, setPrediction] = useState(null);
  const [hint, setHint] = useState("ورّونا يدكم قدام الكاميرا");
  const [progress, setProgress] = useState(null);
  const [sentence, setSentence] = useState("");
  const [tab, setTab] = useState("translate"); // translate | learn | about
  const [modelsStatus, setModelsStatus] = useState(null);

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

  // إعادة المحاولة: نصفّر السيرفر والنتيجة الحالية (النص يبقى)
  const retry = () => {
    sendControl({ type: "reset" });
    setPrediction(null);
    heldLetterRef.current = null;
    collectStartRef.current = null;
    setProgress(mode === "word" ? 0 : null);
  };

  // صفحة "تعلم": نجيب قائمة الحروف والكلمات من السيرفر
  useEffect(() => {
    if (tab === "learn") getModelsStatus().then(setModelsStatus).catch(() => setModelsStatus(null));
  }, [tab]);

  const modelMissing =
    online && health && (mode === "letter" ? !health.letters_model : !health.words_model);

  return (
    <>
      <Background />
      <div className="page">
        <Header tab={tab} onTab={setTab}>
          <ModeToggle mode={mode} onChange={changeMode} />
        </Header>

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

        {/* الكاميرا تظل شغالة حتى لو فتحنا صفحة ثانية، عشان ما تعيد التحميل */}
        <main className={tab === "translate" ? "stage" : "stage hidden"}>
          <div className="col-camera">
            <CameraView landmarker={landmarker} landmarkerError={mpError} onResults={handleResults} />
            <div className="hint glass">
              <BulbIcon />
              <span>{hint}</span>
            </div>
          </div>

          <div className="col-result">
            <PredictionCard
              mode={mode}
              prediction={prediction}
              progress={mode === "word" ? progress : null}
              onSpeak={() => speak(prediction?.text)}
            />
            <div className="actions">
              <button className="btn primary" onClick={() => speak(sentence || prediction?.text)}>
                <MicIcon />
                تحويل إلى صوت
              </button>
              <button className="btn ghost" onClick={retry}>
                <RefreshIcon />
                إعادة المحاولة
              </button>
            </div>
          </div>

          <div className="col-full">
            <SentenceBox text={sentence} onSpace={addSpace} onDelete={deleteLast} onClear={clearAll} />
          </div>
        </main>

        {tab === "learn" && <LearnPage status={modelsStatus} />}
        {tab === "about" && <AboutPage />}

        <footer>
          <StatusBar
            online={online}
            health={health}
            socketStatus={socketStatus}
            mediapipe={mpError ? "error" : mpLoading ? "loading" : "ready"}
          />
          <p className="tip">
            {mode === "letter"
              ? "الحرف ينضاف لما يثبت. عشان تكررون نفس الحرف، نزّلوا يدكم وارجعوا سووه."
              : "سوّوا إشارة الكلمة كاملة، وكل كلمة يتعرف عليها النظام تنضاف للنص."}
          </p>
        </footer>
      </div>
    </>
  );
}
