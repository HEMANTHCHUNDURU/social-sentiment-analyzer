from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from backend import analyze

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze_comments(file: UploadFile = File(...)):
    file_bytes = await file.read()
    result = analyze(file_bytes)
    return result

@app.get("/")
async def root():
    return FileResponse("index.html")