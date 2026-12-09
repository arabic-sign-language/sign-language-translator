import { useEffect, useRef, useState } from "react";
import { DrawingUtils, HandLandmarker } from "@mediapipe/tasks-vision";
import gsap from "gsap";
import { ExpandIcon } from "./Icons.jsx";

/**
 * يشغّل الكاميرا، ويمرر كل فريم على MediaPipe، ويرسم نقاط اليد.
 *
 * مهم: الفيديو والرسم مقلوبين بالـ CSS بس (عشان يبان مثل المراية)،
 * أما الصورة اللي تروح لـ MediaPipe فهي الأصلية (غير مقلوبة)، لأن التدريب كان على صور غير مقلوبة.
 *
 * props:
 *  - landmarker: HandLandmarker جاهز (من useHandLandmarker)
 *  - onResults(hands): ينادى مع كل فريم. hands = [{handedness, landmarks}] (ممكن تكون فاضية)
 */
export default function CameraView({ landmarker, landmarkerError, onResults }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const onResultsRef = useRef(onResults);
  onResultsRef.current = onResults;
  const [cameraError, setCameraError] = useState(null);
  const [cameraReady, setCameraReady] = useState(false);
  const boxRef = useRef(null);
  const scanRef = useRef(null);
  const [handSeen, setHandSeen] = useState(false); // نغير الشكل لما تظهر يد
  const handSeenRef = useRef(false);

  // خط المسح: ينزل ويطلع داخل الإطار لين تظهر يد
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const tween = gsap.fromTo(
      scanRef.current,
      { top: "0%" },
      { top: "100%", duration: 2.4, ease: "sine.inOut", repeat: -1, yoyo: true }
    );
    return () => tween.kill();
  }, []);

  // زر ملء الشاشة
  const toggleFullscreen = () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else boxRef.current?.requestFullscreen?.();
  };

  // 1) تشغيل الكاميرا
  useEffect(() => {
    let stream = null;
    let cancelled = false;
    navigator.mediaDevices
      ?.getUserMedia({ video: { width: 640, height: 480, facingMode: "user" }, audio: false })
      .then((s) => {
        if (cancelled) return s.getTracks().forEach((t) => t.stop());
        stream = s;
        const video = videoRef.current;
        video.srcObject = s;
        video.onloadeddata = () => setCameraReady(true);
        return video.play();
      })
      .catch((e) =>
        setCameraError(
          e?.name === "NotAllowedError"
            ? "ما عندنا إذن للكاميرا. اسمحوا للموقع يستخدم الكاميرا من شريط العنوان."
            : "ما قدرنا نشغل الكاميرا: " + (e?.message || e)
        )
      );
    if (!navigator.mediaDevices) setCameraError("المتصفح ما يدعم الكاميرا (جربوا Chrome على localhost).");
    return () => {
      cancelled = true;
      stream?.getTracks().forEach((t) => t.stop());
    };
  }, []);

  // 2) حلقة الكشف: كل فريم نرسله لـ MediaPipe ونرسم النتيجة
  useEffect(() => {
    if (!landmarker || !cameraReady) return;
    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const drawer = new DrawingUtils(ctx);
    let rafId;
    let lastTime = -1;

    function loop() {
      if (video.readyState >= 2 && video.currentTime !== lastTime) {
        lastTime = video.currentTime;
        if (canvas.width !== video.videoWidth) {
          canvas.width = video.videoWidth;
          canvas.height = video.videoHeight;
        }
        const result = landmarker.detectForVideo(video, performance.now());

        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (const points of result.landmarks) {
          drawer.drawConnectors(points, HandLandmarker.HAND_CONNECTIONS, { color: "#A78BFA", lineWidth: 3 });
          drawer.drawLandmarks(points, { color: "#EDE9FE", fillColor: "#8050F5", lineWidth: 1.5, radius: 4 });
        }

        // نفس الشكل اللي يتوقعه الباك إند
        const hands = result.landmarks.map((points, i) => ({
          handedness: result.handedness[i]?.[0]?.categoryName ?? null,
          landmarks: points.map(({ x, y, z }) => ({ x, y, z })),
        }));
        onResultsRef.current?.(hands);
        // نحدّث الحالة بس لما تتغير (مو كل فريم) عشان الأداء
        if ((hands.length > 0) !== handSeenRef.current) {
          handSeenRef.current = hands.length > 0;
          setHandSeen(handSeenRef.current);
        }
      }
      rafId = requestAnimationFrame(loop);
    }
    rafId = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(rafId);
  }, [landmarker, cameraReady]);

  return (
    <div className={`camera ${handSeen ? "has-hand" : ""}`} ref={boxRef}>
      <video ref={videoRef} className="mirrored" playsInline muted />
      <canvas ref={canvasRef} className="mirrored overlay" />
      <div className="camera-frame" aria-hidden="true">
        <span /><span /><span /><span />
        <i className="scan" ref={scanRef} />
      </div>
      <div className={`camera-pill ${cameraReady ? "on" : ""}`}>
        <span className="dot" />
        {cameraReady ? "الكاميرا نشطة" : "الكاميرا متوقفة"}
      </div>
      <button className="icon-btn camera-expand" onClick={toggleFullscreen} aria-label="ملء الشاشة">
        <ExpandIcon />
      </button>
      {cameraError && <div className="camera-message error">{cameraError}</div>}
      {!cameraError && !cameraReady && <div className="camera-message">جاري تشغيل الكاميرا…</div>}
      {!cameraError && cameraReady && !landmarker && !landmarkerError && (
        <div className="camera-message">جاري تحميل MediaPipe…</div>
      )}
    </div>
  );
}
