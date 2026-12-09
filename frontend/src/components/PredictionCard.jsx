import { useEffect, useRef } from "react";
import gsap from "gsap";
import { PlayIcon, WaveIcon } from "./Icons.jsx";

const reduceMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * بطاقة الترجمة: الحرف أو الكلمة بخط كبير + نسبة الثقة + زر تشغيل الصوت.
 * prediction: {text, confidence, confident, stable} أو null
 * progress: رقم من 0 لـ 1 (وضع الكلمات: كم جمعنا من الحركة)
 */
export default function PredictionCard({ mode, prediction, progress, onSpeak }) {
  const confidence = prediction ? Math.round(prediction.confidence * 100) : 0;
  const faded = prediction && !prediction.confident;
  const textRef = useRef(null);
  const barsRef = useRef(null);
  const ringRef = useRef(null);
  const text = prediction?.text;

  // لما يتغير الحرف/الكلمة: يظهر بحركة (يكبر ويصفى من الضبابية)
  useEffect(() => {
    if (!text || reduceMotion()) return;
    gsap.fromTo(
      textRef.current,
      { scale: 0.6, opacity: 0, filter: "blur(12px)", y: 10 },
      { scale: 1, opacity: 1, filter: "blur(0px)", y: 0, duration: 0.5, ease: "back.out(2)" }
    );
  }, [text]);

  // موجة الصوت: الأعمدة تتحرك لما فيه يد، وتهدأ لما ما فيه
  useEffect(() => {
    if (reduceMotion()) return;
    const bars = barsRef.current.children;
    const tween = text
      ? gsap.to(bars, {
          scaleY: () => gsap.utils.random(0.3, 1),
          duration: 0.35, ease: "sine.inOut", stagger: { each: 0.06, repeat: -1, yoyo: true },
          repeatRefresh: true,
        })
      : gsap.to(bars, { scaleY: 0.35, duration: 0.4 });
    return () => tween.kill();
  }, [Boolean(text)]);

  // الحلقة المتوهجة حول البطاقة تلف ببطء
  useEffect(() => {
    if (reduceMotion()) return;
    const tween = gsap.to(ringRef.current, { "--angle": "360deg", duration: 8, ease: "none", repeat: -1 });
    return () => tween.kill();
  }, []);

  return (
    <section className={`card result ${prediction?.stable ? "stable" : ""}`}>
      <div className="ring" ref={ringRef} aria-hidden="true" />
      <div className="result-icon">
        <div className="eq" ref={barsRef}>
          <i /><i /><i /><i /><i />
        </div>
      </div>
      <div className="result-label">{mode === "letter" ? "الحرف المترجم" : "الإشارة المترجمة"}</div>

      <div ref={textRef} className={`result-text ${mode} ${faded ? "faded" : ""} ${prediction ? "" : "empty"}`}>
        {prediction?.text || "؟"}
      </div>

      <div className="result-meta">
        {prediction ? (
          <>
            <div className="bar"><div style={{ width: `${confidence}%` }} /></div>
            <span>الثقة {confidence}%</span>
          </>
        ) : progress != null ? (
          <>
            <div className="bar collecting"><div style={{ width: `${Math.round(progress * 100)}%` }} /></div>
            <span>جمع الحركة</span>
          </>
        ) : (
          <span className="muted">بانتظار الإشارة</span>
        )}
      </div>

      <div className="divider" />

      <button className="play" onClick={onSpeak} disabled={!prediction}>
        <WaveIcon className="play-wave" />
        <span>تشغيل الصوت</span>
        <span className="play-circle"><PlayIcon width={18} height={18} /></span>
      </button>
    </section>
  );
}
