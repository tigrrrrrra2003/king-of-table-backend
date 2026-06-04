import os
import uuid
import shutil
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn

app = FastAPI()

# --- Настройки ---
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
# Путь к директории для хранения файлов внутри контейнера
UPLOAD_DIR = "/app/uploaded_files"
# Создаем директорию, если её нет
os.makedirs(UPLOAD_DIR, exist_ok=True)
LOGO_FILENAME = "club_logo.png"
LOGO_PATH = os.path.join(UPLOAD_DIR, LOGO_FILENAME)

class AuthData(BaseModel):
    password: str

@app.get("/logo")
async def get_logo():
    """
    Эндпоинт для получения текущего логотипа клуба.
    """
    if not os.path.exists(LOGO_PATH):
        return {"detail": "Logo not found"}, 404
    return FileResponse(LOGO_PATH)

@app.post("/upload-logo")
async def upload_logo(file: UploadFile = File(...), password: str = None):
    """
    Эндпоинт для загрузки нового логотипа. Требует пароль администратора.
    """
    if password != ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Invalid admin password")

    # Валидация типа файла
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Only images are allowed.")

    try:
        # Сохраняем новый файл, перезаписывая старый
        with open(LOGO_PATH, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"message": "Logo uploaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An internal error occurred: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)