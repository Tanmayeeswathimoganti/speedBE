#!/bin/bash

# PostgreSQL setup script for eView Service Backend

echo "Setting up PostgreSQL for eView Service..."

# Install PostgreSQL (macOS with Homebrew)
if ! command -v psql &> /dev/null; then
    echo "Installing PostgreSQL..."
    brew install postgresql
    brew services start postgresql
fi

# Create database and user
echo "Creating database and user..."
psql postgres -c "CREATE USER username WITH PASSWORD 'password';"
psql postgres -c "ALTER USER username CREATEDB;"
psql postgres -c "CREATE DATABASE speedtest OWNER username;"

# Run the database setup script
echo "Setting up database schema..."
psql -U username -d speedtest -f setup_database.sql

echo "PostgreSQL setup complete!"
echo "Database: speedtest"
echo "Username: username"
echo "Password: password"
echo "Host: localhost"
echo "Port: 5432"