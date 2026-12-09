/**
 * صفحات بسيطة: "تعلم لغة الإشارة" (الحروف والكلمات اللي يعرفها المودل) و"عن المشروع"
 */
export function LearnPage({ status }) {
  const letters = status?.letters?.classes ?? [];
  const words = status?.words?.classes ?? [];
  return (
    <section className="card info">
      <h2>تعلم لغة الإشارة</h2>
      <p className="muted">هذي الحروف والكلمات اللي يعرفها النظام الحين. جربوها في صفحة الترجمة.</p>
      <h3>الحروف ({letters.length})</h3>
      {letters.length ? (
        <div className="chips">{letters.map((l) => <span key={l} className="chip">{l}</span>)}</div>
      ) : (
        <p className="muted">مودل الحروف لسه ما تدرب.</p>
      )}
      <h3>الكلمات ({words.length})</h3>
      {words.length ? (
        <div className="chips">{words.map((w) => <span key={w} className="chip word">{w}</span>)}</div>
      ) : (
        <p className="muted">مودل الكلمات لسه ما تدرب.</p>
      )}
    </section>
  );
}

export function AboutPage() {
  return (
    <section className="card info">
      <h2>عن المشروع</h2>
      <p>
        SignVerse يترجم لغة الإشارة العربية (حروف وكلمات) من الكاميرا مباشرة. المتصفح يطلع 21 نقطة
        لكل يد باستخدام MediaPipe، ويرسلها للسيرفر (FastAPI) اللي فيه مودل مدرب يرجع الحرف أو الكلمة.
      </p>
      <ul>
        <li>الحروف: مصنف على شكل اليد في فريم واحد.</li>
        <li>الكلمات: مودل LSTM على حركة اليدين خلال ثانيتين ونص تقريباً.</li>
        <li>الصورة ما تطلع من جهازك، بس النقاط.</li>
      </ul>
    </section>
  );
}
