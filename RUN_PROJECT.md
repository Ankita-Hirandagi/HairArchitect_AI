# HairArchitect AI — How to run

Repo root: `c:/Users/hp/Desktop/hairr/hairr`

## 0) Start the backend (FastAPI)
Open **Terminal 1** and run:

```bat
cd C:\Users\hp\Desktop\hairr\hairr\backend
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

Backend URL: `http://localhost:8000`

## 1) Start the frontend (React/Vite)
Open **Terminal 2** and run:

```bat
cd C:\Users\hp\Desktop\hairr\hairr\frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

## 2) (Optional) Generate test images
Run from the repo root in a third terminal:

```bat
cd C:\Users\hp\Desktop\hairr\hairr
python generate_test_images.py
```

## 3) (Optional) Run backend tests
In Terminal 1 (with `venv` activated):

```bat
pytest
```

## Notes
- If `pip install -r requirements.txt` fails due to a broken venv, recreate it using the `rmdir /s /q venv` + `python -m venv venv` steps above.
- The UI expects the backend at `http://localhost:8000`.
