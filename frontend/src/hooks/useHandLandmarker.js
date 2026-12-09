import { useEffect, useState } from "react";
import { FilesetResolver, HandLandmarker } from "@mediapipe/tasks-vision";

// ملفات MediaPipe (wasm) والمودل نحملها من الإنترنت أول مرة.
// نفس مودل hand_landmarker اللي استخدمناه في التدريب بالباك إند.
const WASM_URL = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.3.0/wasm";
const MODEL_URL =
  "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task";

async function create(delegate) {
  const vision = await FilesetResolver.forVisionTasks(WASM_URL);
  return HandLandmarker.createFromOptions(vision, {
    baseOptions: { modelAssetPath: MODEL_URL, delegate },
    runningMode: "VIDEO", // نعطيه فريمات فيديو متتالية
    numHands: 2, // الكلمات ممكن تحتاج يدين
  });
}

/**
 * يحمّل HandLandmarker مرة وحدة.
 * يرجع { landmarker, loading, error }
 */
export function useHandLandmarker() {
  const [landmarker, setLandmarker] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    let instance = null;

    // نجرب كرت الشاشة (GPU) أول، ولو ما اشتغل نرجع للمعالج (CPU)
    create("GPU")
      .catch(() => create("CPU"))
      .then((lm) => {
        instance = lm;
        if (cancelled) lm.close();
        else setLandmarker(lm);
      })
      .catch((e) => {
        if (cancelled) return;
        // غالباً السبب: ما فيه إنترنت (الملفات تنحمل من الإنترنت أول مرة)
        const detail = e instanceof Error ? e.message : "تأكدوا من اتصال الإنترنت وحدثوا الصفحة";
        setError(detail);
      });

    return () => {
      cancelled = true;
      instance?.close();
    };
  }, []);

  return { landmarker, loading: !landmarker && !error, error };
}
