import { BackspaceIcon, CopyIcon, SpaceIcon, TrashIcon } from "./Icons.jsx";

/**
 * النص اللي يتكون من الحروف/الكلمات + أزرار صغيرة للتحكم
 */
export default function SentenceBox({ text, onSpace, onDelete, onClear }) {
  const copy = () => navigator.clipboard?.writeText(text);

  return (
    <section className="card sentence">
      <div className="sentence-head">
        <span className="sentence-label">النص</span>
        <div className="sentence-actions">
          <button className="icon-btn" onClick={onSpace} title="مسافة (Space)"><SpaceIcon /></button>
          <button className="icon-btn" onClick={onDelete} title="حذف آخر حرف (Backspace)"><BackspaceIcon /></button>
          <button className="icon-btn" onClick={copy} disabled={!text} title="نسخ"><CopyIcon /></button>
          <button className="icon-btn danger" onClick={onClear} disabled={!text} title="مسح الكل"><TrashIcon /></button>
        </div>
      </div>
      <div className="sentence-text">
        {text || <span className="placeholder">الحروف والكلمات اللي تثبت تنضاف هنا…</span>}
        <span className="caret" />
      </div>
    </section>
  );
}
