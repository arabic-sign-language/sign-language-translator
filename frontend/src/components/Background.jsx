import { useEffect, useRef } from "react";
import gsap from "gsap";

/**
 * خلفية متحركة خفيفة بمكتبة GSAP:
 * - بقع إضاءة بنفسجية تتحرك ببطء
 * - خطوط ناعمة (مثل القماش) تتموّج
 * - حروف عربية شفافة تطفو ببطء (هوية المشروع)
 * الحركة بطيئة جداً عشان ما تشتت عن الكاميرا، وتتوقف لو المستخدم مفعّل "تقليل الحركة" في جهازه.
 */
// الحروف اللي تطفو: [الحرف, يسار %, أعلى %, الحجم px]
const FLOATING = [
  ["ا", 6, 22, 90], ["ب", 88, 30, 70], ["ت", 14, 72, 60], ["ج", 80, 78, 96],
  ["س", 48, 12, 54], ["ع", 94, 58, 64], ["م", 3, 48, 72], ["ن", 62, 88, 58],
  ["ه", 30, 90, 80], ["ي", 70, 8, 66], ["ل", 40, 55, 110], ["ك", 22, 36, 50],
];

export default function Background() {
  const root = useRef(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    // gsap.context: يجمع كل الأنيميشن عشان نوقفها كلها مرة وحدة لما الصفحة تتقفل
    const ctx = gsap.context(() => {
      gsap.utils.toArray(".bg-glow").forEach((el, i) => {
        gsap.to(el, {
          x: gsap.utils.random(-120, 120),
          y: gsap.utils.random(-80, 80),
          scale: gsap.utils.random(0.85, 1.2),
          duration: gsap.utils.random(14, 22),
          ease: "sine.inOut",
          repeat: -1,
          yoyo: true,
          delay: i * 1.5,
        });
      });
      gsap.utils.toArray(".bg-letter").forEach((el) => {
        gsap.to(el, {
          y: gsap.utils.random(-60, -20),
          x: gsap.utils.random(-25, 25),
          rotate: gsap.utils.random(-12, 12),
          opacity: gsap.utils.random(0.05, 0.12),
          duration: gsap.utils.random(10, 18),
          ease: "sine.inOut",
          repeat: -1,
          yoyo: true,
          delay: gsap.utils.random(0, 4),
        });
      });
      gsap.utils.toArray(".bg-silk").forEach((el, i) => {
        gsap.to(el, {
          y: i % 2 ? 30 : -30,
          rotate: i % 2 ? 2 : -2,
          opacity: 0.9,
          duration: 12 + i * 3,
          ease: "sine.inOut",
          repeat: -1,
          yoyo: true,
        });
      });
    }, root);

    return () => ctx.revert();
  }, []);

  return (
    <div className="bg" ref={root} aria-hidden="true">
      <div className="bg-glow g1" />
      <div className="bg-glow g2" />
      <div className="bg-glow g3" />
      {FLOATING.map(([ch, left, top, size]) => (
        <span key={ch} className="bg-letter" style={{ left: `${left}%`, top: `${top}%`, fontSize: size }}>
          {ch}
        </span>
      ))}
      <svg className="bg-silk s1" viewBox="0 0 1600 400" preserveAspectRatio="none">
        <path d="M0 300 C 400 120, 800 420, 1600 80" />
        <path d="M0 330 C 420 160, 820 440, 1600 120" />
        <path d="M0 360 C 440 200, 840 460, 1600 160" />
      </svg>
      <svg className="bg-silk s2" viewBox="0 0 1600 400" preserveAspectRatio="none">
        <path d="M0 120 C 500 320, 1000 0, 1600 260" />
        <path d="M0 150 C 520 350, 1020 30, 1600 290" />
      </svg>
    </div>
  );
}
