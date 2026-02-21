"""
Geofencing Service (Core Business Logic)
Implements geofence detection and auto-trip closure.

Features:
1. Circular geofence containment check
2. Distance calculation using Haversine formula
3. Geofence entry/exit detection
4. Auto trip closure on geofence events

Complexity Analysis:
- Point-in-circle check: O(1)
- Haversine distance: O(1)
- Check all geofences: O(n) where n = active geofences
  Optimization: Spatial indexing can reduce to O(log n)

Algorithm Choice:
- Haversine formula for accurate distance on sphere
- Alternative: Vincenty formula (more accurate, slower)
- Trade-off: Accuracy vs Performance
"""
from typing import Optional, List, Tuple
from math import radians, sin, cos, sqrt, atan2
from app.models.geofence import Geofence
from app.services.cache_service import get_cache_service
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()
cache = get_cache_service()


class GeofencingService:
    """
    Geofencing Service Class (OOP - Encapsulation & Single Responsibility)
    
    Handles all geofence-related calculations and logic
    """
    
    @staticmethod
    def haversine_distance(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calculate great-circle distance using Haversine formula
        
        Args:
            lat1, lon1: First point coordinates
            lat2, lon2: Second point coordinates
            
        Returns:
            float: Distance in meters
            
        Complexity: O(1)
        Time: ~1 microsecond per call
        
        Formula: a = sin²(Δφ/2) + cos φ1 ⋅ cos φ2 ⋅ sin²(Δλ/2)
                 c = 2 ⋅ atan2(√a, √(1−a))
                 d = R ⋅ c
        where φ is latitude, λ is longitude, R is earth's radius
        """
        # Earth radius in meters
        R = 6371000
        
        # Convert to radians
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lat = radians(lat2 - lat1)
        delta_lon = radians(lon2 - lon1)
        
        # Haversine formula
        a = sin(delta_lat / 2) ** 2 + \
            cos(lat1_rad) * cos(lat2_rad) * sin(delta_lon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        distance = R * c
        
        return distance
    
    @staticmethod
    def is_point_in_geofence(
        latitude: float,
        longitude: float,
        geofence: Geofence
    ) -> bool:
        """
        Check if point is inside circular geofence
        
        Args:
            latitude: Point latitude
            longitude: Point longitude
            geofence: Geofence object
            
        Returns:
            bool: True if point is inside geofence
            
        Complexity: O(1)
        """
        if not geofence.is_active:
            return False
        
        distance = GeofencingService.haversine_distance(
            latitude,
            longitude,
            geofence.center_latitude,
            geofence.center_longitude
        )
        
        return distance <= geofence.radius_meters
    
    @staticmethod
    def find_containing_geofences(
        latitude: float,
        longitude: float,
        geofences: List[Geofence]
    ) -> List[Geofence]:
        """
        Find all geofences containing the point
        
        Args:
            latitude: Point latitude
            longitude: Point longitude
            geofences: List of geofences to check
            
        Returns:
            List[Geofence]: Containing geofences
            
        Complexity: O(n) where n = number of geofences
        Optimization: Can use R-tree spatial index for O(log n)
        """
        containing = []
        
        for geofence in geofences:
            if GeofencingService.is_point_in_geofence(latitude, longitude, geofence):
                containing.append(geofence)
        
        return containing
    
    @staticmethod
    def detect_geofence_crossing(
        prev_lat: float,
        prev_lon: float,
        curr_lat: float,
        curr_lon: float,
        geofence: Geofence
    ) -> Optional[str]:
        """
        Detect geofence entry or exit
        
        Args:
            prev_lat, prev_lon: Previous position
            curr_lat, curr_lon: Current position
            geofence: Geofence to check
            
        Returns:
            str: "entry", "exit", or None
            
        Complexity: O(1)
        """
        was_inside = GeofencingService.is_point_in_geofence(
            prev_lat, prev_lon, geofence
        )
        is_inside = GeofencingService.is_point_in_geofence(
            curr_lat, curr_lon, geofence
        )
        
        if not was_inside and is_inside:
            return "entry"
        elif was_inside and not is_inside:
            return "exit"
        
        return None
    
    @staticmethod
    def calculate_bearing(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calculate bearing between two points
        
        Args:
            lat1, lon1: Start point
            lat2, lon2: End point
            
        Returns:
            float: Bearing in degrees (0-360)
            
        Complexity: O(1)
        """
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lon = radians(lon2 - lon1)
        
        x = sin(delta_lon) * cos(lat2_rad)
        y = cos(lat1_rad) * sin(lat2_rad) - \
            sin(lat1_rad) * cos(lat2_rad) * cos(delta_lon)
        
        bearing_rad = atan2(x, y)
        bearing_deg = (bearing_rad * 180 / 3.14159265359 + 360) % 360
        
        return bearing_deg
    
    @staticmethod
    def check_speed_anomaly(speed: float) -> bool:
        """
        Check if speed exceeds threshold
        
        Args:
            speed: Current speed in km/h
            
        Returns:
            bool: True if speed is anomalous
            
        Complexity: O(1)
        """
        return speed > settings.max_speed_threshold_kmph
    
    @staticmethod
    def estimate_arrival_time(
        current_lat: float,
        current_lon: float,
        dest_lat: float,
        dest_lon: float,
        average_speed_kmph: float = 30.0
    ) -> float:
        """
        Estimate time to arrival in minutes
        
        Args:
            current_lat, current_lon: Current position
            dest_lat, dest_lon: Destination
            average_speed_kmph: Expected average speed
            
        Returns:
            float: Estimated minutes to arrival
            
        Complexity: O(1)
        """
        distance_m = GeofencingService.haversine_distance(
            current_lat, current_lon,
            dest_lat, dest_lon
        )
        
        distance_km = distance_m / 1000
        time_hours = distance_km / average_speed_kmph
        time_minutes = time_hours * 60
        
        return time_minutes
