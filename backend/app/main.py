from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import research

app = FastAPI(title="AI Research Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(research.router)

@app.get("/")
def root():
    return {"message": "Research Assistant API is running"}