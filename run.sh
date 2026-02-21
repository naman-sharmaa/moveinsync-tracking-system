#!/bin/bash

# MoveInsync Vehicle Tracking System - Run Script

echo "╔════════════════════════════════════════════╗"
echo "║   MoveInsync Vehicle Tracking System       ║"
echo "║   Starting Application...                  ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

# Create logs directory
mkdir -p logs

# Initialize database
echo "🗄️  Initializing database..."
python3 << EOF
import asyncio
from app.database import init_db

async def setup():
    await init_db()
    print("✓ Database initialized")

asyncio.run(setup())
EOF

# Start the application
echo ""
echo "🚀 Starting server..."
echo "📍 API Documentation: http://localhost:8000/api/docs"
echo "📊 Health Check:      http://localhost:8000/health"
echo "📈 Metrics:           http://localhost:8000/metrics"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python -m app.main
