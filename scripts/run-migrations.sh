#!/bin/bash
# Run database migrations using Alembic

set -e

echo "=================================="
echo "Running Database Migrations"
echo "=================================="

# Wait for database to be ready
echo "Waiting for database to be ready..."
until PGPASSWORD=$POSTGRES_PASSWORD psql -h postgres -U $POSTGRES_USER -d $POSTGRES_DB -c '\q' 2>/dev/null; do
  echo "Database is unavailable - sleeping"
  sleep 2
done

echo "✓ Database is ready!"

# Navigate to backend directory
cd /app

# Run migrations
echo "Running Alembic migrations..."
alembic upgrade head

echo "✓ Migrations completed successfully!"

# Initialize admin user and roles
echo "Initializing admin user and roles..."
python /app/scripts/init-admin.py

echo "=================================="
echo "✓ All initialization completed!"
echo "=================================="
