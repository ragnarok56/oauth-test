#!/bin/bash
set -e

echo "Waiting for databases..."
sleep 5

echo "Running migrations for Provider..."
docker-compose run --rm provider python manage.py migrate
echo "Setting up Provider OAuth data..."
docker-compose run --rm provider python manage.py setup_oauth

echo "Running migrations for Client..."
docker-compose run --rm client python manage.py migrate
echo "Creating cache table for Client..."
docker-compose run --rm client python manage.py createcachetable

echo "All systems ready. Use 'docker-compose up' to start."
