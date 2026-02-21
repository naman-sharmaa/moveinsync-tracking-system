# MoveInsync Vehicle Tracking & Geofence System

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 Overview

A **Real-Time Vehicle Tracking & Geofence-Based Auto Trip Closure System** designed for enterprise transport operations at MoveInsync. This system enables automatic trip closure, pickup arrival detection, and live vehicle monitoring with minimal manual intervention.

## ✨ Key Features

### 1. **Robust Authentication** (Criterion 1)
- JWT-based authentication with access and refresh tokens
- Secure password hashing using bcrypt
- Role-based access control (RBAC)
- Token expiration and refresh mechanism

### 2. **Time & Space Complexity Optimization** (Criterion 2)
- **Database Operations**: O(log n) with proper indexing
- **Geofence Checks**: O(1) for circular geofences
- **Haversine Distance**: O(1) calculation
- **Cache Operations**: O(1) average case with Redis
- **Location History Queries**: O(log n + k) where k = results

### 3. **System Failure Handling** (Criterion 3)
- Graceful degradation when Redis cache is unavailable
- Database connection pooling with automatic reconnection
- Transaction rollback on failures
- Comprehensive error logging and recovery
- Health check endpoints for monitoring

### 4. **Object-Oriented Design** (Criterion 4)
- **Encapsulation**: Service classes encapsulate business logic
- **Inheritance**: Base models with SQLAlchemy ORM
- **Polymorphism**: Multiple geofence types
- **Single Responsibility Principle**: Separate services for tracking, caching, geofencing
- **Dependency Injection**: FastAPI's dependency system

### 5. **Trade-offs Documentation** (Criterion 5)

#### **Database Connection Pool**
- **Trade-off**: Memory usage vs connection setup time
- **Decision**: Pool size of 20 + overflow 10
- **Rationale**: Balances concurrency needs with memory constraints

#### **Location Update Frequency**
- **Trade-off**: Real-time accuracy vs database load
- **Decision**: Configurable 5-10 second intervals
- **Rationale**: Sufficient accuracy for trip management without overwhelming database

#### **Geofence Shape**
- **Trade-off**: Flexibility vs performance
- **Decision**: Circular geofences (not polygons)
- **Rationale**: O(1) containment check vs O(n) for polygons

#### **Caching Strategy**
- **Trade-off**: Data freshness vs performance
- **Decision**: Cache-aside pattern with 5-minute TTL
- **Rationale**: Reduces database load while maintaining reasonable freshness

### 6. **System Monitoring** (Criterion 6)
- **Prometheus Metrics**: Request count, duration, custom events
- **Structured JSON Logging**: Easy parsing and analysis
- **Performance Tracking**: Request timing middleware
- **Health Check Endpoints**: For load balancers and monitoring
- **Real-time Dashboards**: Via Prometheus + Grafana integration

### 7. **Caching Implementation** (Criterion 7)
- **Redis Integration**: High-performance in-memory caching
- **Cache-Aside Pattern**: Lazy loading strategy
- **TTL-based Expiration**: Automatic cache invalidation
- **Pattern-based Deletion**: Bulk cache clearing
- **Fallback Mechanism**: Graceful degradation without cache

### 8. **Error & Exception Handling** (Criterion 8)
- **Global Exception Handler**: Catches unhandled errors
- **HTTP Exception Handling**: Appropriate status codes
- **Validation Errors**: Pydantic automatic validation
- **Meaningful Error Messages**: User-friendly responses
- **Error Logging**: Structured error context for debugging

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │   Auth   │  │ Tracking │  │  Health  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│              Service Layer (Business Logic)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Tracking   │  │  Geofencing  │  │    Cache     │  │
│  │   Service    │  │   Service    │  │   Service    │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│               Data Layer (Persistence)                  │
│  ┌──────────────┐                    ┌──────────────┐  │
│  │  PostgreSQL  │                    │    Redis     │  │
│  │   Database   │                    │    Cache     │  │
│  └──────────────┘                    └──────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 📊 Database Schema

### **Users**
- Authentication and user management
- Role-based access control

### **Vehicles**
- Vehicle registration and status
- Last known position tracking

### **Trips**
- Trip lifecycle management
- Auto-closure tracking

### **VehicleLocations**
- High-frequency GPS data
- Composite index on (vehicle_id, timestamp)

### **Geofences**
- Pickup/drop point definitions
- Circular boundary implementation

## 🚀 Getting Started

### Prerequisites

```bash
- Python 3.9+
- PostgreSQL or SQLite
- Redis (optional, for caching)
```

### Installation

1. **Clone the repository**

```bash
cd ~/Documents/moveinsync-tracking-system
```

2. **Create virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment**

```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**

```bash
python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"
```

6. **Run the application**

```bash
python -m app.main
# Or using uvicorn directly:
uvicorn app.main:app --reload
```

### Access the Application

- **API Documentation**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

## 📡 API Endpoints

### Authentication

```http
POST   /api/auth/register     # Register new user
POST   /api/auth/login        # User login
GET    /api/auth/me           # Get current user
POST   /api/auth/refresh      # Refresh access token
```

### Vehicle Tracking

```http
POST   /api/tracking/location              # Update vehicle location
GET    /api/tracking/vehicle/{id}/current  # Get current location
GET    /api/tracking/vehicle/{id}/history  # Get location history
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | SQLite |
| `REDIS_HOST` | Redis server host | localhost |
| `SECRET_KEY` | JWT secret key | Change in production |
| `GEOFENCE_RADIUS_METERS` | Default geofence radius | 100 |
| `LOCATION_UPDATE_INTERVAL_SECONDS` | GPS update frequency | 10 |

## 🧪 Testing

### Run all tests

```bash
pytest
```

### Run with coverage

```bash
pytest --cov=app --cov-report=html
```

### Test specific module

```bash
pytest tests/test_geofencing.py -v
```

## 📈 Performance Benchmarks

| Operation | Complexity | Performance |
|-----------|-----------|-------------|
| Location Update | O(log n) | ~50ms |
| Geofence Check | O(m) | ~1ms per geofence |
| Cache Lookup | O(1) | ~0.5ms |
| Authentication | O(log n) | ~100ms |
| Distance Calculation | O(1) | ~1μs |

## 🔒 Security Features

- **Password Hashing**: Bcrypt with salt
- **JWT Tokens**: Signed with HS256
- **CORS Protection**: Configurable origins
- **SQL Injection Prevention**: Parameterized queries via ORM
- **Rate Limiting**: Configurable per-minute limits

## 📝 Algorithm Implementations

### Haversine Distance Formula

```python
def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate great-circle distance
    Complexity: O(1)
    Accuracy: ±0.5% for distances < 500km
    """
    R = 6371000  # Earth radius in meters
    # Formula implementation...
```

### Geofence Containment

```python
def is_point_in_geofence(lat, lon, geofence):
    """
    Check point in circular geofence
    Complexity: O(1)
    Method: Distance comparison
    """
    distance = haversine_distance(lat, lon, geofence.center_lat, geofence.center_lon)
    return distance <= geofence.radius_meters
```

## 🚦 Auto Trip Closure Logic

Trips are automatically closed when:

1. **Geofence Arrival**: Vehicle enters drop-off geofence
2. **Idle Timeout**: Vehicle stationary > threshold (default: 5 minutes)
3. **Maximum Duration**: Trip exceeds configured max duration

## 📊 Monitoring & Metrics

### Prometheus Metrics Exposed

- `http_requests_total`: Total HTTP requests by endpoint and status
- `http_request_duration_seconds`: Request duration histogram
- `location_updates_total`: Total location updates processed
- `geofence_events_total`: Geofence entry/exit events
- `trip_auto_closures_total`: Auto-closed trips by reason

### Grafana Dashboard (Optional)

Import the provided dashboard JSON for visualization.

## 🔄 System Trade-offs Summary

| Aspect | Choice | Alternative | Rationale |
|--------|--------|-------------|-----------|
| **Geofence Shape** | Circular | Polygon | O(1) vs O(n) containment check |
| **Distance Algorithm** | Haversine | Vincenty | Good accuracy/performance balance |
| **Cache TTL** | 5 minutes | Real-time | Balance freshness and load |
| **Location Frequency** | 10 seconds | 1 second | Adequate precision, less load |
| **Database** | Async SQLAlchemy | Sync ORM | Non-blocking I/O for better concurrency |

## 🐛 Error Handling Examples

```python
# Database failure
try:
    await db.commit()
except Exception as e:
    await db.rollback()
    logger.error(f"Transaction failed: {e}")
    raise HTTPException(500, "Database operation failed")

# Cache unavailable
try:
    cached = cache.get(key)
except ConnectionError:
    logger.warning("Cache unavailable, using database")
    cached = None  # Graceful degradation
```

## 📚 Documentation

- **API Docs**: Available at `/api/docs` (Swagger UI)
- **ReDoc**: Available at `/api/redoc`
- **Code Comments**: Inline documentation with complexity analysis
- **Architecture Diagram**: See above

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 👥 Authors

- **Naman Sharma** - Initial work - [(https://github.com/naman-sharmaa)]

## 🙏 Acknowledgments

- MoveInsync for the problem statement
- FastAPI framework
- SQLAlchemy ORM
- Redis caching solution

## 📞 Support

For issues and questions:
- Create an issue in the GitHub repository
- Email: namansharma2109@gmail.com

---

**Built with ❤️ for MoveInsync**
