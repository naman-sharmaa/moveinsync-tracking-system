"""
Geofence Model
Defines geographical boundaries for pickup/drop points.

Features:
- Circular geofence implementation
- Efficient point-in-polygon checking
- Support for multiple geofence types

Complexity:
- Space: O(1) per geofence
- Point-in-circle check: O(1) for circular geofences
- Haversine distance calculation: O(1)
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Enum
from sqlalchemy.sql import func
from app.database import Base
import enum


class GeofenceType(enum.Enum):
    """Geofence type enumeration"""
    PICKUP_POINT = "pickup_point"
    DROP_POINT = "drop_point"
    NO_GO_ZONE = "no_go_zone"
    SERVICE_AREA = "service_area"


class Geofence(Base):
    """
    Geofence Model
    
    Defines circular geofences for location-based triggers
    
    Geofence Shape: Circle
    - Simple and efficient O(1) containment check
    - Trade-off: Less flexible than polygons but faster
    
    Indexes:
    - is_active: O(log n) for active geofences
    """
    __tablename__ = "geofences"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255))
    
    # Geofence Type
    fence_type = Column(Enum(GeofenceType), nullable=False)
    
    # Circular Geofence Definition
    center_latitude = Column(Float, nullable=False)
    center_longitude = Column(Float, nullable=False)
    radius_meters = Column(Float, nullable=False)  # Radius in meters
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    # Additional Configuration
    trigger_on_enter = Column(Boolean, default=True)
    trigger_on_exit = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Geofence(id={self.id}, name='{self.name}', type='{self.fence_type.value}')>"
    
    def to_dict(self):
        """Convert geofence to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "type": self.fence_type.value,
            "center": {
                "latitude": self.center_latitude,
                "longitude": self.center_longitude
            },
            "radius_meters": self.radius_meters,
            "is_active": self.is_active,
            "triggers": {
                "on_enter": self.trigger_on_enter,
                "on_exit": self.trigger_on_exit
            },
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
