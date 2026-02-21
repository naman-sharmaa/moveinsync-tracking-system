"""
Vehicle Location Model
Stores GPS location data from vehicle tracking.

Features:
- High-frequency location updates
- Efficient storage with indexing
- Speed anomaly detection

Complexity:
- Space: O(n) where n = number of updates
- Insert: O(log n) with indexing
- Query by vehicle: O(log n + k) where k = results

Trade-offs:
- Store all locations vs aggregated data: Full data for accuracy, more storage
- Update frequency vs database load: Configurable interval balances both
"""
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class VehicleLocation(Base):
    """
    Vehicle Location Model
    
    Stores real-time GPS coordinates streamed from vehicles
    
    Optimizations:
    - Composite index on (vehicle_id, timestamp) for range queries
    - Partitioning strategy can be applied for large datasets
    """
    __tablename__ = "vehicle_locations"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), index=True)
    
    # GPS Data
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    speed = Column(Float, default=0.0)  # km/h
    bearing = Column(Float)  # Direction in degrees (0-360)
    altitude = Column(Float)  # Meters above sea level
    accuracy = Column(Float)  # GPS accuracy in meters
    
    # Metadata
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Anomaly Detection
    speed_anomaly = Column(Float)  # Indicates if speed exceeds threshold
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="locations")
    
    # Composite index for efficient time-series queries
    # Supporting query: "Get all locations for vehicle X between time A and B"
    __table_args__ = (
        Index('idx_vehicle_timestamp', 'vehicle_id', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<VehicleLocation(vehicle_id={self.vehicle_id}, lat={self.latitude}, lon={self.longitude}, time={self.timestamp})>"
    
    def to_dict(self):
        """Convert location to dictionary"""
        return {
            "id": self.id,
            "vehicle_id": self.vehicle_id,
            "trip_id": self.trip_id,
            "coordinates": {
                "latitude": self.latitude,
                "longitude": self.longitude,
                "accuracy": self.accuracy
            },
            "speed": self.speed,
            "bearing": self.bearing,
            "altitude": self.altitude,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "speed_anomaly": self.speed_anomaly
        }
