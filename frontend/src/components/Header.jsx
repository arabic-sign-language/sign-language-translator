import { BookIcon, HandLogo, InfoIcon, VideoIcon } from "./Icons.jsx";

const TABS = [
  { id: "translate", label: "الترجمة", Icon: VideoIcon },
  { id: "learn", label: "تعلم لغة الإشارة", Icon: BookIcon },
  { id: "about", label: "عن المشروع", Icon: InfoIcon },
];

/** الهيدر: الشعار + القائمة + (على اليسار) أي عناصر نمررها مثل زر حروف/كلمات */
export default function Header({ tab, onTab, children }) {
  return (
    <header className="topbar glass">
      <div className="brand">
        <HandLogo className="brand-icon" />
        <div>
          <div className="brand-name">SignVerse</div>
          <div className="brand-sub">Sign Language Translator</div>
        </div>
      </div>
      <nav className="nav">
        {TABS.map(({ id, label, Icon }) => (
          <button key={id} className={tab === id ? "active" : ""} onClick={() => onTab(id)}>
            <Icon />
            <span>{label}</span>
          </button>
        ))}
      </nav>
      <div className="topbar-end">{children}</div>
    </header>
  );
}
