#!/bin/bash
# Docker entrypoint script for backend service

set -e

echo "=================================="
echo "Cash Gift AI Backend Starting"
echo "=================================="

# Wait for database
echo "Waiting for database..."
until PGPASSWORD=$POSTGRES_PASSWORD psql -h postgres -U $POSTGRES_USER -d $POSTGRES_DB -c '\q' 2>/dev/null; do
  echo "Database is unavailable - sleeping"
  sleep 2
done
echo "✓ Database is ready!"

# Wait for Redis
echo "Waiting for Redis..."
until redis-cli -h redis -a $REDIS_PASSWORD ping 2>/dev/null; do
  echo "Redis is unavailable - sleeping"
  sleep 2
done
echo "✓ Redis is ready!"

# Run migrations
echo "Running database migrations..."
alembic upgrade head
echo "✓ Migrations completed!"

# Start application
echo "Starting FastAPI application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
