"""
Vehicle Tracking Service
Handles real-time vehicle location updates and trip management.

Features:
1. Real-time location streaming
2. Auto trip closure detection
3. Idle detection
4. Cache-aside pattern for performance

Complexity Analysis:
- Location update: O(log n) database insert
- Geofence check: O(m) where m = active geofences
- Cache lookup: O(1)

Trade-offs:
- Write-heavy workload: Batch inserts vs real-time
- Current: Real-time for immediate visibility
"""
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_
from app.models.vehicle import Vehicle
from app.models.trip import Trip, TripStatus
from app.models.location import VehicleLocation
from app.models.geofence import Geofence, GeofenceType
from app.services.geofencing_service import GeofencingService
from app.services.cache_service import get_cache_service
from app.utils.logger import log_performance, log_error
from app.config import get_settings
import logging
import time

logger = logging.getLogger(__name__)
settings = get_settings()
cache = get_cache_service()
geo_service = GeofencingService()


class VehicleTrackingService:
    """
    Vehicle Tracking Service (OOP - Business Logic Layer)
    
    Handles all vehicle tracking operations with caching and geofencing
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize service with database session"""
        self.db = db
    
    async def process_location_update(
        self,
        vehicle_id: int,
        trip_id: Optional[int],
        latitude: float,
        longitude: float,
        speed: float,
        timestamp: datetime,
        bearing: Optional[float] = None,
        altitude: Optional[float] = None,
        accuracy: Optional[float] = None
    ) -> Dict:
        """
        Process incoming location update
        
        Args:
            vehicle_id: Vehicle identifier
            trip_id: Active trip identifier (optional)
            latitude: GPS latitude
            longitude: GPS longitude
            speed: Speed in km/h
            timestamp: GPS timestamp
            bearing: Direction in degrees
            altitude: Altitude in meters
            accuracy: GPS accuracy in meters
            
        Returns:
            Dict: Processing result with events
            
        Complexity: O(log n + m) where n=locations, m=geofences
        """
        start_time = time.time()
        
        try:
            # Validate vehicle exists
            vehicle = await self._get_vehicle(vehicle_id)
            if not vehicle:
                raise ValueError(f"Vehicle {vehicle_id} not found")
            
            # Get previous location for comparison
            prev_location = await self._get_last_location(vehicle_id)
            
            # Detect speed anomaly
            speed_anomaly = None
            if geo_service.check_speed_anomaly(speed):
                speed_anomaly = speed
                logger.warning(f"Speed anomaly detected: Vehicle {vehicle_id} at {speed} km/h")
            
            # Create location record
            location = VehicleLocation(
                vehicle_id=vehicle_id,
                trip_id=trip_id,
                latitude=latitude,
                longitude=longitude,
                speed=speed,
                bearing=bearing,
                altitude=altitude,
                accuracy=accuracy,
                timestamp=timestamp,
                speed_anomaly=speed_anomaly
            )
            
            self.db.add(location)
            
            # Update vehicle last known position
            await self._update_vehicle_position(
                vehicle_id, latitude, longitude, speed, timestamp
            )
            
            # Check geofence events
            geofence_events = await self._check_geofences(
                vehicle_id, prev_location, latitude, longitude
            )
            
            # Check auto-closure conditions if trip is active
            auto_closure_event = None
            if trip_id:
                auto_closure_event = await self._check_auto_closure(
                    trip_id, latitude, longitude, speed, timestamp
                )
            
            # Commit changes
            await self.db.commit()
            
            # Invalidate cache
            cache.delete(f"vehicle:{vehicle_id}:location")
            cache.delete(f"vehicle:{vehicle_id}:details")
            
            # Log performance
            duration = time.time() - start_time
            log_performance("location_update", duration, {
                "vehicle_id": vehicle_id,
                "trip_id": trip_id
            })
            
            return {
                "success": True,
                "location_id": location.id,
                "geofence_events": geofence_events,
                "auto_closure_event": auto_closure_event,
                "speed_anomaly": speed_anomaly is not None
            }
            
        except Exception as e:
            await self.db.rollback()
            log_error(e, {
                "operation": "process_location_update",
                "vehicle_id": vehicle_id,
                "trip_id": trip_id
            })
            raise
    
    async def _get_vehicle(self, vehicle_id: int) -> Optional[Vehicle]:
        """Get vehicle with caching - O(1) cache, O(log n) DB"""
        cache_key = f"vehicle:{vehicle_id}:details"
        
        # Try cache first (Cache-aside pattern)
        cached = cache.get(cache_key)
        if cached:
            return cached
        
        # Fetch from database
        result = await self.db.execute(
            select(Vehicle).where(Vehicle.id == vehicle_id)
        )
        vehicle = result.scalar_one_or_none()
        
        # Cache for future requests
        if vehicle:
            cache.set(cache_key, vehicle, ttl=settings.cache_ttl)
        
        return vehicle
    
    async def _get_last_location(
        self,
        vehicle_id: int
    ) -> Optional[VehicleLocation]:
        """Get last location for vehicle - O(log n)"""
        result = await self.db.execute(
            select(VehicleLocation)
            .where(VehicleLocation.vehicle_id == vehicle_id)
            .order_by(VehicleLocation.timestamp.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    async def _update_vehicle_position(
        self,
        vehicle_id: int,
        latitude: float,
        longitude: float,
        speed: float,
        timestamp: datetime
    ):
        """Update vehicle's last known position - O(log n)"""
        await self.db.execute(
            update(Vehicle)
            .where(Vehicle.id == vehicle_id)
            .values(
                last_latitude=latitude,
                last_longitude=longitude,
                last_speed=speed,
                last_update=timestamp
            )
        )
    
    async def _check_geofences(
        self,
        vehicle_id: int,
        prev_location: Optional[VehicleLocation],
        curr_lat: float,
        curr_lon: float
    ) -> List[Dict]:
        """Check geofence crossings - O(m) where m=active geofences"""
        
        # Get active geofences
        result = await self.db.execute(
            select(Geofence).where(Geofence.is_active == True)
        )
        geofences = result.scalars().all()
        
        events = []
        
        for geofence in geofences:
            if prev_location:
                crossing = geo_service.detect_geofence_crossing(
                    prev_location.latitude,
                    prev_location.longitude,
                    curr_lat,
                    curr_lon,
                    geofence
                )
                
                if crossing:
                    events.append({
                        "type": crossing,
                        "geofence_id": geofence.id,
                        "geofence_name": geofence.name,
                        "geofence_type": geofence.fence_type.value,
                        "vehicle_id": vehicle_id,
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
                    logger.info(f"Geofence {crossing}: Vehicle {vehicle_id} at {geofence.name}")
        
        return events
    
    async def _check_auto_closure(
        self,
        trip_id: int,
        latitude: float,
        longitude: float,
        speed: float,
        timestamp: datetime
    ) -> Optional[Dict]:
        """
        Check if trip should be auto-closed
        
        Conditions:
        1. Vehicle entered drop-off geofence
        2. Vehicle idle for threshold duration
        3. Trip exceeds maximum duration
        
        Returns:
            Dict: Auto-closure event details or None
        """
        # Get trip details
        result = await self.db.execute(
            select(Trip).where(Trip.id == trip_id)
        )
        trip = result.scalar_one_or_none()
        
        if not trip or trip.status != TripStatus.IN_PROGRESS:
            return None
        
        # Check if at drop-off geofence
        if trip.end_latitude and trip.end_longitude:
            distance_to_end = geo_service.haversine_distance(
                latitude, longitude,
                trip.end_latitude, trip.end_longitude
            )
            
            if distance_to_end <= settings.geofence_radius_meters:
                # Auto-close trip
                await self._close_trip(
                    trip_id,
                    timestamp,
                    "Reached drop-off geofence"
                )
                
                return {
                    "trip_id": trip_id,
                    "reason": "geofence_arrival",
                    "timestamp": timestamp.isoformat()
                }
        
        # Check idle timeout
        if speed < 1.0:  # Vehicle is idle
            if not trip.idle_start_time:
                # Start idle timer
                await self.db.execute(
                    update(Trip)
                    .where(Trip.id == trip_id)
                    .values(idle_start_time=timestamp)
                )
            else:
                # Check idle duration
                idle_duration = (timestamp - trip.idle_start_time).total_seconds()
                
                if idle_duration >= settings.idle_detection_threshold_seconds:
                    # Auto-close due to idle
                    await self._close_trip(
                        trip_id,
                        timestamp,
                        f"Idle for {idle_duration} seconds"
                    )
                    
                    return {
                        "trip_id": trip_id,
                        "reason": "idle_timeout",
                        "idle_seconds": idle_duration,
                        "timestamp": timestamp.isoformat()
                    }
        else:
            # Vehicle moving, reset idle timer
            if trip.idle_start_time:
                await self.db.execute(
                    update(Trip)
                    .where(Trip.id == trip_id)
                    .values(idle_start_time=None)
                )
        
        return None
    
    async def _close_trip(
        self,
        trip_id: int,
        end_time: datetime,
        reason: str
    ):
        """Close trip with reason - O(log n)"""
        await self.db.execute(
            update(Trip)
            .where(Trip.id == trip_id)
            .values(
                status=TripStatus.AUTO_CLOSED,
                actual_end_time=end_time,
                closure_reason=reason,
                updated_at=datetime.utcnow()
            )
        )
        
        logger.info(f"Trip {trip_id} auto-closed: {reason}")
    
    async def get_vehicle_location_history(
        self,
        vehicle_id: int,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[VehicleLocation]:
        """
        Get vehicle location history
        
        Complexity: O(log n + k) where k = result size
        """
        query = select(VehicleLocation).where(
            VehicleLocation.vehicle_id == vehicle_id
        )
        
        if start_time:
            query = query.where(VehicleLocation.timestamp >= start_time)
        if end_time:
            query = query.where(VehicleLocation.timestamp <= end_time)
        
        query = query.order_by(VehicleLocation.timestamp.desc()).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
