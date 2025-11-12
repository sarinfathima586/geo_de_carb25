import os, shutil, time
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from backend.database import Base, SessionLocal, engine
from backend.models import Image

# ✅ Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS enable (frontend → backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ✅ Upload folder
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


# DB dependency
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()


@app.get("/")
def home():
    return {"message": "FastAPI backend is running ✅"}


@app.post("/upload")
def upload(file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = f"{int(time.time()*1000)}_{file.filename.replace(' ', '_')}"
    filepath = f"{UPLOAD_DIR}/{filename}"

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    url = f"http://127.0.0.1:8000/uploads/{filename}"

    img = Image(filename=filename, url=url)
    db.add(img)
    db.commit()
    db.refresh(img)

    return {"url": url, "id": img.id}
