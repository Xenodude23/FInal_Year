from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel, field_validator
import bleach, csv, io, random, hashlib, os
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from database import engine, Base, get_db
from models import Service, ClickLog, Feedback

# Create tables on startup
Base.metadata.create_all(bind=engine)

# 🔒 Rate Limiter
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Namma Chennai E-Sevai Hub API", version="1.4.0")
app.state.limiter = limiter

def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return StreamingResponse(iter([f'{{"detail": "Too many requests. Please wait."}}']), status_code=429, media_type="application/json")
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)

# 🔐 Simple Secure Auth (SHA-256 + Salt) - Demo-Friendly
# In production, use bcrypt/Argon2 via environment variables
ADMIN_SALT = os.getenv("ADMIN_SALT", "chennai-hub-2024-salt")  # Simple salt
ADMIN_PASSWORD_HASH = hashlib.sha256((ADMIN_SALT + "chennai2024").encode()).hexdigest()

class LoginPayload(BaseModel):
    password: str

class TicketUpdatePayload(BaseModel):
    ticket_id: str
    new_status: str

    @field_validator("new_status")
    @classmethod
    def validate_status(cls, v):
        if v not in {"Submitted", "In Progress", "Resolved"}:
            raise ValueError("Must be: Submitted, In Progress, Resolved")
        return v

# 🛡️ Schemas
class ClickPayload(BaseModel):
    service_id: int

class FeedbackPayload(BaseModel):
    service_id: int
    issue_type: str
    comment: str = ""
    phone_number: str = ""

    @field_validator("issue_type")
    @classmethod
    def validate_issue_type(cls, v):
        allowed = {"Site Down", "App Crashing", "CSC Closed", "Confusing UI"}
        if v not in allowed: raise ValueError(f"Allowed: {', '.join(allowed)}")
        return v

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        cleaned = v.replace(" ", "").replace("-", "")
        if v and not (cleaned.isdigit() and 10 <= len(cleaned) <= 12):
            raise ValueError("Phone must be 10-12 digits")
        return cleaned

# 🔐 Auth Dependency & Endpoints
def require_admin(request: Request):
    token = request.cookies.get("admin_session")
    if not token or token != "authenticated":
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.post("/api/admin/login")
@limiter.limit("5/minute")
def admin_login(payload: LoginPayload, request: Request):
    # Simple SHA-256 hash check (demo-friendly, no bcrypt dependency issues)
    attempt_hash = hashlib.sha256((ADMIN_SALT + payload.password).encode()).hexdigest()
    if attempt_hash == ADMIN_PASSWORD_HASH:
        response = StreamingResponse(iter([b'{"status":"success"}']), media_type="application/json")
        response.set_cookie(key="admin_session", value="authenticated", httponly=True, secure=False, samesite="lax", max_age=3600, path="/")
        return response
    raise HTTPException(status_code=401, detail="Incorrect password")

@app.get("/api/admin/logout")
def admin_logout():
    response = StreamingResponse(iter([b'{"status":"logged_out"}']), media_type="application/json")
    response.delete_cookie(key="admin_session", path="/")
    return response

@app.get("/api/admin/check-auth")
def check_auth(request: Request):
    require_admin(request)
    return {"authenticated": True}

# 🌐 CORS & Static
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_home(): return FileResponse("static/index.html")

@app.get("/admin")
def serve_admin(): return FileResponse("static/admin.html")

# 🌐 Ticket Generation
def generate_ticket_id():
    return f"CHN-{datetime.now().year}-{random.randint(1000, 9999)}"

# 🌍 CITIZEN ENDPOINTS
@app.get("/api/services")
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.is_active == True).all()

@app.post("/api/click")
@limiter.limit("20/minute")
def log_click(payload: ClickPayload, request: Request, db: Session = Depends(get_db)):
    if not db.query(Service).filter(Service.id == payload.service_id).first():
        raise HTTPException(status_code=404, detail="Service not found")
    db.add(ClickLog(service_id=payload.service_id, clicked_at=datetime.now()))
    db.commit()
    return {"status": "success"}

@app.post("/api/feedback")
@limiter.limit("5/minute")
def submit_feedback(payload: FeedbackPayload, request: Request, db: Session = Depends(get_db)):
    safe_comment = bleach.clean(payload.comment, tags=[], strip=True)
    safe_phone = bleach.clean(payload.phone_number, tags=[], strip=True)
    if not db.query(Service).filter(Service.id == payload.service_id).first():
        raise HTTPException(status_code=404, detail="Service not found")
    ticket_id = generate_ticket_id()
    fb = Feedback(service_id=payload.service_id, issue_type=payload.issue_type, comment=safe_comment, phone_number=safe_phone, ticket_id=ticket_id, status="Submitted", created_at=datetime.now())
    db.add(fb)
    db.commit()
    return {"status": "success", "ticket_id": ticket_id}

@app.get("/api/track-ticket/{ticket_id}")
def track_ticket(ticket_id: str, db: Session = Depends(get_db)):
    fb = db.query(Feedback).filter(Feedback.ticket_id == ticket_id.upper()).first()
    if not fb: raise HTTPException(status_code=404, detail="Ticket not found")
    svc_name = db.query(Service.name).filter(Service.id == fb.service_id).scalar() or "Unknown"
    return {"ticket_id": fb.ticket_id, "status": fb.status, "issue_type": fb.issue_type, "service_name": svc_name, "created_at": fb.created_at.strftime("%Y-%m-%d %H:%M")}

# 🔐 ADMIN ENDPOINTS (Protected)
@app.get("/api/admin/click-stats")
@limiter.limit("10/minute")
def get_click_stats(request: Request, db: Session = Depends(get_db)):
    require_admin(request)
    services = db.query(Service).all()
    return [{"service_name": s.name, "click_count": db.query(ClickLog).filter(ClickLog.service_id == s.id).count()} for s in services]

@app.get("/api/admin/feedback-reports")
@limiter.limit("10/minute")
def get_feedback_reports(request: Request, db: Session = Depends(get_db)):
    require_admin(request)
    reports = db.query(Feedback, Service.name).join(Service, Feedback.service_id == Service.id, isouter=True).order_by(Feedback.created_at.desc()).limit(50).all()
    return [{"id": f.id, "ticket_id": f.ticket_id, "status": f.status, "service_name": name or "Unknown", "issue_type": f.issue_type, "comment": f.comment, "phone": f.phone_number, "created_at": f.created_at.strftime("%Y-%m-%d %H:%M")} for f, name in reports]

@app.post("/api/admin/update-ticket")
@limiter.limit("20/minute")
def update_ticket(payload: TicketUpdatePayload, request: Request, db: Session = Depends(get_db)):
    require_admin(request)
    fb = db.query(Feedback).filter(Feedback.ticket_id == payload.ticket_id.upper()).first()
    if not fb: raise HTTPException(status_code=404, detail="Ticket not found")
    fb.status = payload.new_status
    fb.updated_at = datetime.now()
    db.commit()
    return {"status": "success", "message": f"Status updated to {payload.new_status}"}

# 📥 CSV EXPORT (Protected)
@app.get("/api/admin/export/feedback")
def export_feedback_csv(request: Request, db: Session = Depends(get_db)):
    require_admin(request)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Ticket ID", "Service", "Issue", "Comment", "Phone", "Status", "Created At"])
    reports = db.query(Feedback, Service.name).join(Service, Feedback.service_id == Service.id, isouter=True).order_by(Feedback.created_at.desc()).all()
    for f, name in reports: writer.writerow([f.ticket_id, name or "Unknown", f.issue_type, f.comment or "", f.phone_number or "", f.status, f.created_at.strftime("%Y-%m-%d %H:%M:%S")])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=feedback_reports.csv"})

@app.get("/api/admin/export/clicks")
def export_clicks_csv(request: Request, db: Session = Depends(get_db)):
    require_admin(request)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Service", "Clicked At"])
    logs = db.query(ClickLog, Service.name).join(Service, ClickLog.service_id == Service.id).order_by(ClickLog.clicked_at.desc()).all()
    for log, name in logs: writer.writerow([name or "Unknown", log.clicked_at.strftime("%Y-%m-%d %H:%M:%S")])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=click_logs.csv"})