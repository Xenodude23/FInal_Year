from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    official_url = Column(String, nullable=False)
    description = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    click_logs = relationship("ClickLog", back_populates="service")
    feedbacks = relationship("Feedback", back_populates="service")

class ClickLog(Base):
    __tablename__ = "click_logs"
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"))
    clicked_at = Column(DateTime, default=datetime.now)
    service = relationship("Service", back_populates="click_logs")

class Feedback(Base):
    __tablename__ = "feedbacks"
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id"))
    issue_type = Column(String, nullable=False)
    comment = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    # 🎫 NEW TICKETING FIELDS
    ticket_id = Column(String, unique=True, nullable=True, index=True)
    status = Column(String, default="Submitted")  # Submitted, In Progress, Resolved
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    service = relationship("Service", back_populates="feedbacks")