# مترجم لغة الإشارة العربية | Arabic Sign Language Translator

نظام يتعرّف على الحروف والكلمات بلغة الإشارة العربية من الكاميرا باستخدام MediaPipe Hands ومصنّف بسيط، مع واجهة خلفية FastAPI وواجهة أمامية React (Vite).

Recognizes Arabic sign language letters and words from a webcam using MediaPipe Hands landmarks and a simple classifier, with a FastAPI backend and a React (Vite) frontend.

## هيكل المشروع | Project structure

```
backend/
  app/
    main.py              # FastAPI entry point
    routes/predict.py    # prediction endpoint
    services/            # model loading & prediction logic
  ml/
    collect_data.py      # collect landmarks from webcam
    split_data.py        # split into train / val / test
    train_letters.py     # train letters model
    train_words.py       # train words model
    evaluate.py          # evaluate models
  data/{raw,train,val,test}/   # datasets (not committed)
  models/                # trained models (not committed)
  requirements.txt
frontend/
  src/{components,pages,api}/  # React app (Vite)
```

## التشغيل | Getting started

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

ملفات البيانات والنماذج الكبيرة لا تُرفع على GitHub.
Large data and model files are not committed to GitHub.
