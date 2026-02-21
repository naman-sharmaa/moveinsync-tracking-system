"""
Vehicle Model
Represents vehicles in the tracking system.

OOP Principles:
- Encapsulation of vehicle data
- Data integrity through constraints

Complexity:
- Space: O(1) per vehicle
- Lookup: O(log n) with indexing on vehicle_number
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Vehicle(Base):
    """
    Vehicle Model
    
    Stores vehicle information and current status
    
    Indexes:
    - vehicle_number: O(log n) lookup
    - registration_number: O(log n) lookup
    """
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(50), unique=True, index=True, nullable=False)
    registration_number = Column(String(50), unique=True, index=True, nullable=False)
    
    # Vehicle Details
    make = Column(String(50))
    model = Column(String(50))
    year = Column(Integer)
    capacity = Column(Integer, default=10)  # Passenger capacity
    
    # Current Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    
    # Last Known Position
    last_latitude = Column(Float)
    last_longitude = Column(Float)
    last_speed = Column(Float)  # km/h
    last_update = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    trips = relationship("Trip", back_populates="vehicle", cascade="all, delete-orphan")
    locations = relationship("VehicleLocation", back_populates="vehicle", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Vehicle(id={self.id}, number='{self.vehicle_number}', registration='{self.registration_number}')>"
    
    def to_dict(self):
        """Convert vehicle to dictionary"""
        return {
            "id": self.id,
            "vehicle_number": self.vehicle_number,
            "registration_number": self.registration_number,
            "make": self.make,
            "model": self.model,
            "year": self.year,
            "capacity": self.capacity,
            "is_active": self.is_active,
            "is_available": self.is_available,
            "last_position": {
                "latitude": self.last_latitude,
                "longitude": self.last_longitude,
                "speed": self.last_speed,
                "timestamp": self.last_update.isoformat() if self.last_update else None
            } if self.last_latitude and self.last_longitude else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
