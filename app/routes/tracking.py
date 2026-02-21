"""
Vehicle Tracking Routes
Handles real-time location updates and tracking operations.

Core functionality for vehicle GPS streaming
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.services.tracking_service import VehicleTrackingService
from app.utils.security import get_current_user
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/tracking", tags=["Vehicle Tracking"])


# Request/Response Models
class LocationUpdate(BaseModel):
    """
    Location update payload from vehicle device
    
    As specified in case study requirements
    """
    vehicle_id: int = Field(..., description="Unique vehicle identifier")
    trip_id: Optional[int] = Field(None, description="Active trip ID")
    latitude: float = Field(..., ge=-90, le=90, description="GPS latitude")
    longitude: float = Field(..., ge=-180, le=180, description="GPS longitude")
    speed: float = Field(..., ge=0, description="Speed in km/h")
    timestamp: datetime = Field(..., description="GPS timestamp")
    bearing: Optional[float] = Field(None, ge=0, le=360, description="Direction in degrees")
    altitude: Optional[float] = Field(None, description="Altitude in meters")
    accuracy: Optional[float] = Field(None, description="GPS accuracy in meters")


class LocationResponse(BaseModel):
    id: int
    vehicle_id: int
    latitude: float
    longitude: float
    speed: float
    timestamp: datetime
    bearing: Optional[float]


class TrackingResponse(BaseModel):
    success: bool
    message: str
    location_id: Optional[int]
    geofence_events: List[dict]
    auto_closure_event: Optional[dict]
    speed_anomaly: bool


@router.post("/location", response_model=TrackingResponse)
async def update_vehicle_location(
    location: LocationUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Process vehicle location update
    
    Main API endpoint for GPS streaming as per case study
    
    Frequency: Configurable (every 5-10 seconds)
    
    Complexity: O(log n + m) where n=locations, m=geofences
    
    Error Handling:
    - Validates vehicle existence
    - Handles database failures
    - Logs anomalies
    """
    try:
        tracking_service = VehicleTrackingService(db)
        
        result = await tracking_service.process_location_update(
            vehicle_id=location.vehicle_id,
            trip_id=location.trip_id,
            latitude=location.latitude,
            longitude=location.longitude,
            speed=location.speed,
            timestamp=location.timestamp,
            bearing=location.bearing,
            altitude=location.altitude,
            accuracy=location.accuracy
        )
        
        return TrackingResponse(
            success=True,
            message="Location updated successfully",
            location_id=result["location_id"],
            geofence_events=result["geofence_events"],
            auto_closure_event=result["auto_closure_event"],
            speed_anomaly=result["speed_anomaly"]
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Location update failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Location update failed"
        )


@router.get("/vehicle/{vehicle_id}/history", response_model=List[LocationResponse])
async def get_location_history(
    vehicle_id: int,
    start_time: Optional[datetime] = Query(None, description="Start time filter"),
    end_time: Optional[datetime] = Query(None, description="End time filter"),
    limit: int = Query(100, le=1000, description="Maximum records to return"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get vehicle location history
    
    Supports time-range filtering for analytics
    
    Complexity: O(log n + k) where k = result size
    """
    try:
        tracking_service = VehicleTrackingService(db)
        
        locations = await tracking_service.get_vehicle_location_history(
            vehicle_id=vehicle_id,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        return [
            LocationResponse(
                id=loc.id,
                vehicle_id=loc.vehicle_id,
                latitude=loc.latitude,
                longitude=loc.longitude,
                speed=loc.speed,
                timestamp=loc.timestamp,
                bearing=loc.bearing
            )
            for loc in locations
        ]
        
    except Exception as e:
        logger.error(f"Failed to get location history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve location history"
        )


@router.get("/vehicle/{vehicle_id}/current")
async def get_current_location(
    vehicle_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get vehicle's current/last known location
    
    Optimized with caching
    
    Complexity: O(1) with cache, O(log n) without
    """
    try:
        tracking_service = VehicleTrackingService(db)
        
        location = await tracking_service._get_last_location(vehicle_id)
        
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No location data found for vehicle"
            )
        
        return LocationResponse(
            id=location.id,
            vehicle_id=location.vehicle_id,
            latitude=location.latitude,
            longitude=location.longitude,
            speed=location.speed,
            timestamp=location.timestamp,
            bearing=location.bearing
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get current location: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve current location"
        )
