# Quick Start Guide

## MoveInsync Vehicle Tracking System

### 🚀 Quick Setup (5 minutes)

#### Option 1: Using Docker (Recommended)

```bash
# 1. Navigate to project directory
cd ~/Documents/moveinsync-tracking-system

# 2. Start all services
docker-compose up -d

# 3. Check status
docker-compose ps

# 4. View logs
docker-compose logs -f app

# 5. Access the application
open http://localhost:8000/api/docs
```

#### Option 2: Local Development

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python -m app.main

# 4. Access the application
open http://localhost:8000/api/docs
```

### 📝 First Steps

#### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testdriver",
    "email": "driver@moveinsync.com",
    "password": "SecurePass123!",
    "full_name": "Test Driver",
    "role": "driver"
  }'
```

#### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testdriver&password=SecurePass123!"
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {...}
}
```

#### 3. Send Location Update

```bash
export TOKEN="your-access-token-here"

curl -X POST "http://localhost:8000/api/tracking/location" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": 1,
    "trip_id": null,
    "latitude": 28.5355,
    "longitude": 77.3910,
    "speed": 45.5,
    "timestamp": "2026-02-22T10:30:00Z"
  }'
```

### 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_geofencing.py -v
```

### 📊 Monitoring

#### Prometheus Metrics
```bash
curl http://localhost:8000/metrics
```

#### Health Check
```bash
curl http://localhost:8000/health
```

### 🛠️ Useful Commands

#### Docker Commands

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# View logs for specific service
docker-compose logs -f postgres

# Rebuild application
docker-compose build app

# Access database
docker-compose exec postgres psql -U postgres -d moveinsync_db
```

#### Database Commands

```bash
# Access database shell
docker-compose exec postgres psql -U postgres -d moveinsync_db

# List tables
\dt

# Query locations
SELECT * FROM vehicle_locations LIMIT 10;

# Exit
\q
```

### 🐛 Troubleshooting

#### Port Already in Use

```bash
# Check what's using the port
lsof -i :8000

# Kill the process
kill -9 <PID>
```

#### Database Connection Error

```bash
# Check PostgreSQL status
docker-compose ps postgres

# Restart database
docker-compose restart postgres
```

#### Redis Connection Error

```bash
# Check Redis status
docker-compose exec redis redis-cli ping

# Should return: PONG
```

### 📚 Next Steps

1. **Read the Documentation**: Check `README.md` for full feature list
2. **Review Design**: See `DESIGN.md` for architecture details
3. **Explore API**: Use Swagger UI at `/api/docs`
4. **Run Tests**: Ensure everything works with `pytest`
5. **Deploy**: Follow deployment guide for production setup

### 🎯 Demo Scenario

#### Complete End-to-End Test

```bash
# 1. Register user
# 2. Login and save token
# 3. Create vehicle (admin endpoint)
# 4. Create trip
# 5. Send location updates (simulate GPS)
# 6. Watch auto-closure happen
# 7. View trip history
```

See `tests/test_integration.py` for automated version.

### 📞 Support

- **Issues**: Open an issue on GitHub
- **Documentation**: Check `/api/docs` endpoint
- **Email**: support@moveinsync.com

---

**Happy Tracking! 🚗📍**
