# مترجم لغة الإشارة العربية | Arabic Sign Language Translator

نظام يتعرّف على الحروف والكلمات بلغة الإشارة العربية من الكاميرا باستخدام MediaPipe Hands ومصنّف بسيط، مع واجهة خلفية FastAPI وواجهة أمامية React (Vite).

Recognizes Arabic sign language letters and words from a webcam using MediaPipe Hands landmarks and a simple classifier, with a FastAPI backend and a React (Vite) frontend.

## هيكل المشروع | Project structure

```
backend/
  app/
    main.py                # FastAPI app, CORS, /health
    config.py              # all paths and settings
    labels.py              # folder name -> Arabic letter
    schemas.py             # request / response shapes
    routes/predict.py      # REST: /predict/letter, /predict/word, /models/status
    routes/ws.py           # WebSocket: /ws/predict (live camera stream)
    services/landmarks.py  # landmark normalization (shared by API + training)
    services/model_store.py# load models, run predictions
    services/predictor.py  # live helpers (stable letter, word window)
  ml/
    download_data.py       # 0. download letters dataset from Kaggle
    collect_data.py        # (optional) record your own samples with the webcam
    process_letters.py     # 1. images -> landmarks CSV
    process_words.py       # 1. videos -> landmark sequences
    split_data.py          # 2. train / val / test = 70 / 15 / 15
    train_letters.py       # 3. Random Forest vs MLP -> models/letters_model.pkl
    train_words.py         # 3. LSTM -> models/words_model.keras
    evaluate.py            # 4. accuracy + confusion matrix -> reports/
    hand_detector.py       # MediaPipe HandLandmarker wrapper
  data/raw/letters/<letter>/*.jpg     # (not committed)
  data/raw/words/<word>/*.mp4         # (not committed)
  models/                  # trained models (committed, small)
frontend/                  # React app (Vite)
  .env.example             # VITE_API_URL = backend address
  src/
    api/config.js          # API_URL / WS_URL from .env
    api/client.js          # GET /health
    hooks/useHandLandmarker.js # load MediaPipe HandLandmarker in the browser
    hooks/useSignSocket.js # WebSocket /ws/predict (auto-reconnect)
    hooks/useHealth.js     # server + models status every 5 s
    components/CameraView.jsx    # camera + MediaPipe + draw hand points
    components/PredictionCard.jsx# big letter / word + confidence
    components/SentenceBox.jsx   # text + space / delete / clear / copy / speak
    components/ModeToggle.jsx    # letters / words
    components/StatusBar.jsx     # connection indicators
    pages/TranslatorPage.jsx     # puts everything together
```

## مين يحتاج إيش؟ | Who needs what

- **مستخدم الموقع:** يفتح الموقع ويستخدمه بس. ما يحتاج أي حساب ولا توكن.
- **باقي الفريق:** `git clone` ثم تشغيل السيرفر (الخطوة ١ و ٤). المودلات المدربة مرفوعة في `backend/models/`، فما يحتاجون داتا ولا كاجل.
- **شخص واحد بس (اللي يدرب):** يحمّل الداتا ويدرب (الخطوة ٢ و ٣)، وبعدها يرفع ملفات `backend/models/` على GitHub:
  `git add backend/models && git commit -m "Update models" && git push`

الداتا نفسها (`data/raw`) ما تنرفع لأنها كبيرة.

## ١) التثبيت | Setup

Python 3.11 – 3.13.

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**كل الأوامر تحت تنشغل من داخل مجلد `backend/`.** All commands below run from `backend/`.

## ٢) الداتا | Data

**الحروف:** نحمّلها من كاجل بأمر واحد:

```bash
python -m ml.download_data
```

يحمّل [RGB Arabic Alphabets Sign Language Dataset](https://www.kaggle.com/datasets/muhammadalbrham/rgb-arabic-alphabets-sign-language-dataset) وينسخ الصور إلى `data/raw/letters/<letter>/`.

**Kaggle token** (غالباً ما يحتاج لأن الداتا عامة. ولو طلب تسجيل دخول، يسويه اللي يدرب بس ومرة وحدة): من [kaggle.com/settings](https://www.kaggle.com/settings) ← API ← **Create New Token**. ينزل ملف `kaggle.json`، حطوه في:
- Windows: `C:\Users\<اسمك>\.kaggle\kaggle.json`
- Mac / Linux: `~/.kaggle/kaggle.json`

(ArASL2018 الأصلية من [Mendeley](https://data.mendeley.com/datasets/y7pckrw6z2/1) تشتغل بعد: فكوا الضغط وحطوا مجلد كل حرف في `data/raw/letters/`.)

**الكلمات:** من [KArSL](https://hamzah-luqman.github.io/KArSL) اختاروا ٨–١٠ كلمات وحطوا فيديوهات كل كلمة في مجلد باسمها:
`data/raw/words/مرحبا/*.mp4`. (مجلدات صور الفريمات من KArSL تشتغل بعد.)

**تسجيل داتا من الكاميرا (اختياري، ويحسن الدقة كثير):**

```bash
python -m ml.collect_data --mode letter --label Beh        # SPACE = 20 صورة
python -m ml.collect_data --mode word --label مرحبا         # SPACE = فيديو 2.5 ثانية
```

## ٣) التدريب | Training pipeline

```bash
python -m ml.process_letters      # images -> data/processed/letters.csv
python -m ml.process_words        # videos -> data/processed/words.npz
python -m ml.split_data           # 70 / 15 / 15
python -m ml.train_letters        # -> models/letters_model.pkl
python -m ml.train_words          # -> models/words_model.keras
python -m ml.evaluate             # accuracy + reports/confusion_*.png
```

`process_letters` يطبع نسبة الصور اللي لقى فيها MediaPipe يد لكل حرف. لو النسبة قليلة لحرف معين، ضيفوا له صور من الكاميرا.
Tip: `python -m ml.process_letters --limit 200` for a quick test run.

## ٤) تشغيل السيرفر | Run the API

```bash
uvicorn app.main:app --reload
```

افتحوا http://127.0.0.1:8000/docs وجربوا الـ endpoints. السيرفر يشتغل حتى لو المودلات مو موجودة (يرجع 503 لين تدربونها). بعد التدريب: `POST /models/reload` بدل إعادة التشغيل.

| Endpoint | Body | Returns |
|---|---|---|
| `GET /health` | | server + which models are loaded |
| `GET /models/status` | | classes of each model |
| `POST /predict/letter` | `{"landmarks": [21 × {x,y,z}], "handedness": "Right"}` | `{"text": "ب", "confidence": 0.93, "top": [...]}` |
| `POST /predict/word` | `{"frames": [{"hands": [{"landmarks": [...], "handedness": "Left"}]}, ...]}` | `{"text": "مرحبا", ...}` |
| `WS /ws/predict` | one message per camera frame: `{"mode": "letter" \| "word", "hands": [...]}` or `{"type": "reset"}` | `letter` / `no_hand` / `collecting` / `word` / `error` messages |

## ٥) تشغيل الواجهة | Run the frontend

تحتاجون [Node.js](https://nodejs.org) (نسخة 20 أو أحدث، نزلوا LTS). تأكدوا إنه منزّل: `node -v`

افتحوا Terminal **ثاني** (السيرفر يظل شغال في الأول) وشغلوا:

```bash
cd frontend
npm install        # مرة وحدة بس: ينزّل المكتبات (React, Vite, MediaPipe) في node_modules
npm run dev        # يشغّل الموقع
```

افتحوا http://localhost:5173 في **Chrome**، واسمحوا للموقع يستخدم الكاميرا.

- أول مرة يحمّل MediaPipe من الإنترنت (تقريباً ١٠ ميقا)، فلازم يكون فيه نت.
- فوق فيه نقاط الحالة: لازم "السيرفر شغال" و"متصل" و"MediaPipe" تكون خضراء. "مودل الحروف/الكلمات" تخضر بعد التدريب.
- **وضع الحروف:** سوّوا الحرف وثبتوا يدكم، أول ما يثبت (٥ فريمات) ينضاف للنص. عشان تكررون نفس الحرف نزّلوا يدكم وارجعوا. الكيبورد: `Space` مسافة، `Backspace` حذف.
- **وضع الكلمات:** سوّوا إشارة الكلمة كاملة (تقريباً ثانيتين ونص)، والكلمة تنضاف للنص.

**لو السيرفر على عنوان ثاني:** انسخوا `frontend/.env.example` إلى `frontend/.env` وغيروا `VITE_API_URL`، وبعدها أعيدوا `npm run dev`. وأضيفوا عنوان الواجهة في `CORS_ORIGINS` في `backend/app/config.py`.

**نسخة نهائية للنشر:** `npm run build` تطلع الموقع جاهز في `frontend/dist/`.

## ٦) النشر على الإنترنت | Deploy (Render + Vercel)

الباك إند على **Render** والفرونت على **Vercel**. الاثنين ينشرون من GitHub مباشرة، وكل ما رفعتوا تعديل على `main` يتحدث الموقع لحاله.

**قبل كل شي:** لازم يكون `backend/models/letters_model.pkl` مرفوع على GitHub، وإلا السيرفر يشتغل بس ما يترجم.

### أ) الباك إند على Render
1. من [dashboard.render.com](https://dashboard.render.com): **New** ← **Web Service** ← اختاروا الريبو.
2. عبّوا الإعدادات كذا:
   - **Root Directory:** `backend`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements-api.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type:** Free
3. في **Environment Variables** أضيفوا:
   - `PYTHON_VERSION` = `3.12.8` (عشان تطابق نسخة التدريب)
   - `CORS_ORIGINS` = رابط موقعكم على Vercel (تضيفونه بعد الخطوة ب، مثل `https://signverse.vercel.app`)
4. اضغطوا **Deploy**. لما يخلص، افتحوا `https://<اسمكم>.onrender.com/health`، ولازم يطلع لكم `"status":"ok"`.

`requirements-api.txt` فيه مكتبات السيرفر بس، لأن TensorFlow وMediaPipe ثقيلة على الخطة المجانية. لو رفعتوا مودل الكلمات، شيلوا `#` من سطر `tensorflow` فيه.
**مهم:** لو طلع خطأ في تحميل مودل الحروف، ثبتوا نفس نسخة scikit-learn اللي دربتوا فيها. تعرفونها بالأمر `pip show scikit-learn`، وبعدها تكتبونها في الملف مثل `scikit-learn==1.6.1`.

### ب) الفرونت على Vercel
1. من [vercel.com/new](https://vercel.com/new) اختاروا الريبو.
2. **Root Directory:** `frontend`. الـ Framework يطلع **Vite** لحاله.
3. في **Environment Variables** أضيفوا:
   - `VITE_API_URL` = رابط Render (مثل `https://signverse-api.onrender.com`، بدون `/` في آخره)
4. اضغطوا **Deploy**، وخذوا رابط الموقع.
5. ارجعوا لـ Render وحطوا هالرابط في `CORS_ORIGINS`. Render يعيد تشغيل السيرفر لحاله بعد ما تحفظون.

**ملاحظة:** السيرفر المجاني في Render ينام لو محد استخدمه شوي، وأول فتح بعدها ياخذ تقريباً دقيقة لين يصحى. والنقاط تحت في الموقع توضح لكم متى يتصل.

### ملاحظات للفرونت إند | Notes for the frontend

- استخدموا `@mediapipe/tasks-vision` (HandLandmarker, `numHands: 2`) وأرسلوا `result.landmarks[i]` و `result.handedness[i][0].categoryName` كما هي.
- أرسلوا النقاط من صورة الكاميرا **الأصلية**؛ اقلبوا العرض بس (CSS `transform: scaleX(-1)`)، لا تقلبون الصورة نفسها قبل MediaPipe. التدريب كان على صور غير مقلوبة.
- وضع الحروف: الرد فيه `stable: true` لما نفس الحرف يتكرر ٥ فريمات، استخدموه عشان تضيفون الحرف للنص.
- وضع الكلمات: السيرفر يجمع آخر 2.5 ثانية ويتوقع كل ٥ فريمات. الإعدادات في `app/config.py`.

## كيف يشتغل | How it works

1. MediaPipe يطلع 21 نقطة لكل يد.
2. `services/landmarks.py` يخلي النقاط نسبةً للمعصم ويقسمها على حجم اليد (عشان مكان اليد وبعدها عن الكاميرا ما يأثر)، واليد اليسرى تنعكس عشان تشبه اليمنى.
3. الحروف: 63 رقم ← Random Forest أو MLP.
4. الكلمات: 30 فريم × 130 رقم (اليدين + مكان المعصم) ← LSTM.

الداتا ما تنرفع على GitHub، بس المودلات المدربة تنرفع عشان الكل يشغل المشروع مباشرة.
Datasets are not committed; trained models are, so the app works right after cloning.
