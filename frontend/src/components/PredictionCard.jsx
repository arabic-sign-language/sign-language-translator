/**
 * يعرض الحرف أو الكلمة المتوقعة بخط كبير + نسبة الثقة.
 * prediction: {text, confidence, confident, stable} أو null
 * hint: نص صغير تحت (مثلاً "ما فيه يد")
 * progress: رقم من 0 لـ 1 (لوضع الكلمات: كم جمعنا من الفريمات)
 */
export default function PredictionCard({ mode, prediction, hint, progress }) {
  const confidence = prediction ? Math.round(prediction.confidence * 100) : 0;
  const faded = prediction && !prediction.confident;

  return (
    <div className={`prediction ${prediction?.stable ? "stable" : ""}`}>
      <div className="prediction-label">{mode === "letter" ? "الحرف" : "الكلمة"}</div>
      <div className={`prediction-text ${mode} ${faded ? "faded" : ""} ${prediction ? "" : "empty"}`}>
        {prediction?.text || "؟"}
      </div>
      {prediction && (
        <div className="confidence">
          <div className="confidence-bar">
            <div style={{ width: `${confidence}%` }} />
          </div>
          <span>{confidence}%</span>
        </div>
      )}
      {progress != null && (
        <div className="confidence collecting">
          <div className="confidence-bar">
            <div style={{ width: `${Math.round(progress * 100)}%` }} />
          </div>
          <span>جمع الحركة</span>
        </div>
      )}
      <div className="prediction-hint">{hint}</div>
    </div>
  );
}
