from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
from database import engine, Base, get_db
from models import Service, ClickLog, Feedback

# Auto-create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Namma Chennai E-Sevai Hub API", version="1.0.0")

# CORS for frontend
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# Serve static frontend files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_home():
    return FileResponse("static/index.html")

@app.get("/admin")
def serve_admin():
    return FileResponse("static/admin.html")

# Pydantic Schemas
class ClickPayload(BaseModel):
    service_id: int

class FeedbackPayload(BaseModel):
    service_id: int
    issue_type: str
    comment: str = ""
    phone_number: str = ""

# 🌍 CITIZEN ENDPOINTS
@app.get("/api/services")
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.is_active == True).all()

@app.post("/api/click")
def log_click(payload: ClickPayload, db: Session = Depends(get_db)):
    db.add(ClickLog(service_id=payload.service_id, clicked_at=datetime.now()))
    db.commit()
    return {"status": "success"}

@app.post("/api/feedback")
def submit_feedback(payload: FeedbackPayload, db: Session = Depends(get_db)):
    db.add(Feedback(
        service_id=payload.service_id,
        issue_type=payload.issue_type,
        comment=payload.comment,
        phone_number=payload.phone_number,
        created_at=datetime.now()
    ))
    db.commit()
    return {"status": "success"}

# 🔐 ADMIN ENDPOINTS
@app.get("/api/admin/click-stats")
def get_click_stats(db: Session = Depends(get_db)):
    services = db.query(Service).all()
    stats = []
    for svc in services:
        count = db.query(ClickLog).filter(ClickLog.service_id == svc.id).count()
        stats.append({"service_name": svc.name, "click_count": count})
    return stats

@app.get("/api/admin/feedback-reports")
def get_feedback_reports(db: Session = Depends(get_db)):
    reports = db.query(Feedback, Service.name)\
        .join(Service, Feedback.service_id == Service.id, isouter=True)\
        .order_by(Feedback.created_at.desc())\
        .limit(50).all()
    return [{
        "id": f.id,
        "service_name": name if name else "Unknown",
        "issue_type": f.issue_type,
        "comment": f.comment,
        "phone": f.phone_number,
        "created_at": f.created_at.strftime("%Y-%m-%d %H:%M")
    } for f, name in reports]