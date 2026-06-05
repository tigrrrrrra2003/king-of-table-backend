import os
import shutil
from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
UPLOAD_DIR = "/app/uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)
LOGO_PATH = os.path.join(UPLOAD_DIR, "club_logo.png")

@app.get("/")
async def root():
    return {"status": "ok", "message": "KING of TABLE API is running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/logo")
async def get_logo():
    if not os.path.exists(LOGO_PATH):
        raise HTTPException(status_code=404, detail="Logo not found")
    return FileResponse(LOGO_PATH)

@app.post("/upload-logo")
async def upload_logo(file: UploadFile = File(...), password: str = None):
    if password != ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Invalid admin password")
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type")
    with open(LOGO_PATH, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"message": "Logo uploaded successfully"}

@app.post("/webhook")
async def telegram_webhook(request: Request):
    try:
        update = await request.json()
        print(f"Webhook received: {update}")
        return {"status": "ok", "message": "Webhook received"}
    except Exception as e:
        print(f"Webhook error: {e}")
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))  # изменено на 8080
    uvicorn.run(app, host="0.0.0.0", port=port)