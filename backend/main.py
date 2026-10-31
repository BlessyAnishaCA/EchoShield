from fastapi import FastAPI, UploadFile, File
import shutil
import os
from analyzer import analyze_audio

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def health_check():
    return {"status": "EchoShield backend is running"}

@app.post("/analyze")
async def analyze(audio_file: UploadFile = File(...)):
    # Save the uploaded file temporarily so librosa can read it
    temp_path = f"temp_{audio_file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(audio_file.file, buffer)

    try:
        result = analyze_audio(temp_path)
    finally:
        # Clean up the temp file whether it succeeded or failed
        os.remove(temp_path)

    return result