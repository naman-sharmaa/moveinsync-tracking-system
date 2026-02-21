"""
Unit Tests for Geofencing Service
Tests core algorithms and edge cases
"""
import pytest
from app.services.geofencing_service import GeofencingService
from app.models.geofence import Geofence, GeofenceType


class TestGeofencingService:
    """Test cases for geofencing algorithms"""
    
    def test_haversine_distance_same_point(self):
        """Test distance calculation for same point - should be 0"""
        distance = GeofencingService.haversine_distance(
            28.5355, 77.3910,  # Point A
            28.5355, 77.3910   # Point A (same)
        )
        assert distance == 0.0
    
    def test_haversine_distance_known_distance(self):
        """Test distance calculation with known distance"""
        # Delhi to Bangalore approximate distance: ~1740 km
        distance = GeofencingService.haversine_distance(
            28.6139, 77.2090,  # Delhi
            12.9716, 77.5946   # Bangalore
        )
        # Should be approximately 1740000 meters (±10%)
        assert 1500000 < distance < 1900000
    
    def test_point_in_geofence_inside(self):
        """Test point inside circular geofence"""
        geofence = Geofence(
            name="Test Geofence",
            fence_type=GeofenceType.PICKUP_POINT,
            center_latitude=28.5355,
            center_longitude=77.3910,
            radius_meters=100.0,
            is_active=True
        )
        
        # Point 50 meters away (inside 100m radius)
        is_inside = GeofencingService.is_point_in_geofence(
            28.5360, 77.3910, geofence
        )
        assert is_inside is True
    
    def test_point_in_geofence_outside(self):
        """Test point outside circular geofence"""
        geofence = Geofence(
            name="Test Geofence",
            fence_type=GeofenceType.PICKUP_POINT,
            center_latitude=28.5355,
            center_longitude=77.3910,
            radius_meters=100.0,
            is_active=True
        )
        
        # Point far away (outside radius)
        is_inside = GeofencingService.is_point_in_geofence(
            28.6355, 77.3910, geofence
        )
        assert is_inside is False
    
    def test_point_in_inactive_geofence(self):
        """Test point in inactive geofence - should return False"""
        geofence = Geofence(
            name="Inactive Geofence",
            fence_type=GeofenceType.PICKUP_POINT,
            center_latitude=28.5355,
            center_longitude=77.3910,
            radius_meters=100.0,
            is_active=False  # Inactive
        )
        
        is_inside = GeofencingService.is_point_in_geofence(
            28.5355, 77.3910, geofence  # Exact center
        )
        assert is_inside is False
    
    def test_geofence_crossing_entry(self):
        """Test detecting entry into geofence"""
        geofence = Geofence(
            name="Test Geofence",
            fence_type=GeofenceType.PICKUP_POINT,
            center_latitude=28.5355,
            center_longitude=77.3910,
            radius_meters=100.0,
            is_active=True
        )
        
        # From outside to inside
        crossing = GeofencingService.detect_geofence_crossing(
            28.6355, 77.3910,  # Outside
            28.5355, 77.3910,  # Inside (center)
            geofence
        )
        assert crossing == "entry"
    
    def test_geofence_crossing_exit(self):
        """Test detecting exit from geofence"""
        geofence = Geofence(
            name="Test Geofence",
            fence_type=GeofenceType.PICKUP_POINT,
            center_latitude=28.5355,
            center_longitude=77.3910,
            radius_meters=100.0,
            is_active=True
        )
        
        # From inside to outside
        crossing = GeofencingService.detect_geofence_crossing(
            28.5355, 77.3910,  # Inside (center)
            28.6355, 77.3910,  # Outside
            geofence
        )
        assert crossing == "exit"
    
    def test_geofence_crossing_none(self):
        """Test no crossing when staying inside"""
        geofence = Geofence(
            name="Test Geofence",
            fence_type=GeofenceType.PICKUP_POINT,
            center_latitude=28.5355,
            center_longitude=77.3910,
            radius_meters=100.0,
            is_active=True
        )
        
        # Both inside
        crossing = GeofencingService.detect_geofence_crossing(
            28.5355, 77.3910,  # Inside
            28.5356, 77.3910,  # Still inside
            geofence
        )
        assert crossing is None
    
    def test_speed_anomaly_detection_normal(self):
        """Test speed anomaly detection - normal speed"""
        is_anomaly = GeofencingService.check_speed_anomaly(60.0)
        assert is_anomaly is False
    
    def test_speed_anomaly_detection_high(self):
        """Test speed anomaly detection - high speed"""
        is_anomaly = GeofencingService.check_speed_anomaly(150.0)
        assert is_anomaly is True
    
    def test_bearing_calculation(self):
        """Test bearing calculation"""
        bearing = GeofencingService.calculate_bearing(
            28.5355, 77.3910,  # Start
            28.6355, 77.3910   # End (north)
        )
        # Should be close to 0 degrees (north)
        assert 350 < bearing or bearing < 10
    
    def test_estimate_arrival_time(self):
        """Test ETA calculation"""
        eta = GeofencingService.estimate_arrival_time(
            28.5355, 77.3910,  # Current
            28.6355, 77.3910,  # Destination (~11 km)
            40.0  # 40 km/h average speed
        )
        # Should be approximately 16-17 minutes
        assert 10 < eta < 25


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
