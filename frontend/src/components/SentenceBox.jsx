/**
 * النص اللي يتكون من الحروف/الكلمات + أزرار التحكم
 */
export default function SentenceBox({ text, onSpace, onDelete, onClear }) {
  const copy = () => navigator.clipboard?.writeText(text);
  const speak = () => {
    if (!text.trim() || !window.speechSynthesis) return;
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "ar-SA";
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  };

  return (
    <div className="sentence">
      <div className="sentence-label">النص</div>
      <div className="sentence-text">
        {text || <span className="placeholder">الحروف اللي تثبت تنضاف هنا…</span>}
        <span className="caret" />
      </div>
      <div className="sentence-actions">
        <button onClick={onSpace}>مسافة</button>
        <button onClick={onDelete}>حذف</button>
        <button onClick={onClear} className="danger">مسح الكل</button>
        <button onClick={copy} disabled={!text}>نسخ</button>
        <button onClick={speak} disabled={!text.trim()}>🔊 نطق</button>
      </div>
    </div>
  );
}
