"""
Trip Model
Represents employee transport trips with auto-closure capability.

Features:
- Trip lifecycle management
- Auto-closure detection
- Geofence-based status updates

Complexity:
- Space: O(1) per trip
- Status update: O(1)
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Enum, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class TripStatus(enum.Enum):
    """Trip status enumeration"""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    AUTO_CLOSED = "auto_closed"


class TripType(enum.Enum):
    """Trip type enumeration"""
    PICKUP = "pickup"
    DROP = "drop"


class Trip(Base):
    """
    Trip Model
    
    Manages trip lifecycle and auto-closure logic
    
    Indexes:
    - vehicle_id: O(log n) for vehicle trips
    - status: O(log n) for active trips filtering
    - scheduled_time: O(log n) for time-based queries
    """
    __tablename__ = "trips"
    
    id = Column(Integer, primary_key=True, index=True)
    trip_code = Column(String(50), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Trip Details
    trip_type = Column(Enum(TripType), nullable=False)
    status = Column(Enum(TripStatus), default=TripStatus.SCHEDULED, nullable=False, index=True)
    
    # Route Information
    start_latitude = Column(Float)
    start_longitude = Column(Float)
    end_latitude = Column(Float)
    end_longitude = Column(Float)
    
    # Timing
    scheduled_time = Column(DateTime(timezone=True), nullable=False, index=True)
    actual_start_time = Column(DateTime(timezone=True))
    actual_end_time = Column(DateTime(timezone=True))
    
    # Distance and Duration
    planned_distance_km = Column(Float)
    actual_distance_km = Column(Float)
    duration_minutes = Column(Integer)
    
    # Auto-Closure Fields
    idle_start_time = Column(DateTime(timezone=True))
    auto_closure_eligible = Column(Boolean, default=False)
    closure_reason = Column(String(100))
    
    # Additional Info
    notes = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="trips")
    # driver = relationship("User", back_populates="trips", foreign_keys=[driver_id])
    
    def __repr__(self):
        return f"<Trip(id={self.id}, code='{self.trip_code}', status='{self.status.value}')>"
    
    def to_dict(self):
        """Convert trip to dictionary"""
        return {
            "id": self.id,
            "trip_code": self.trip_code,
            "vehicle_id": self.vehicle_id,
            "driver_id": self.driver_id,
            "trip_type": self.trip_type.value,
            "status": self.status.value,
            "route": {
                "start": {
                    "latitude": self.start_latitude,
                    "longitude": self.start_longitude
                } if self.start_latitude and self.start_longitude else None,
                "end": {
                    "latitude": self.end_latitude,
                    "longitude": self.end_longitude
                } if self.end_latitude and self.end_longitude else None
            },
            "timing": {
                "scheduled": self.scheduled_time.isoformat() if self.scheduled_time else None,
                "actual_start": self.actual_start_time.isoformat() if self.actual_start_time else None,
                "actual_end": self.actual_end_time.isoformat() if self.actual_end_time else None,
            },
            "distance_km": self.actual_distance_km or self.planned_distance_km,
            "duration_minutes": self.duration_minutes,
            "auto_closure": {
                "eligible": self.auto_closure_eligible,
                "reason": self.closure_reason
            },
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
