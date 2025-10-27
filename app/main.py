from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database import Base, engine
from . import models
from .routers import staff, rooms, meetings, assignments

app = FastAPI(title="Conference Room Support Assignment API")

Base.metadata.create_all(bind=engine)

app.include_router(staff.router)
app.include_router(rooms.router)
app.include_router(meetings.router)
app.include_router(assignments.router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def root():
    return FileResponse("app/static/index.html")

@app.get("/health")
def health():
    return {"status": "ok"}
