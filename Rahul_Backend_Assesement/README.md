# Customer Data Pipeline

[![Docker](https://img.shields.io/badge/Docker-20.10+-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal.svg)](https://fastapi.tiangolo.com/)
[![Flask](https://img.shields.io/badge/Flask-2.3+-lightgrey.svg)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)](https://www.postgresql.org/)

A production-ready data pipeline that demonstrates modern microservices architecture with Docker containerization. The pipeline ingests customer data from a Flask mock server into PostgreSQL using FastAPI, featuring automatic data synchronization and RESTful APIs.

## Table of Contents
- [Architecture Overview](#architecture-overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Testing Guide](#testing-guide)
- [Database Schema](#database-schema)
- [Performance Metrics](#performance-metrics)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

##  Architecture Overview
┌─────────────────────────────────────────────────────────────────┐
│ DOCKER COMPOSE │
│ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────┐ │
│ │ Flask Mock │ │ FastAPI │ │ PostgreSQL │ │
│ │ Server │──│ Pipeline │──│ Database │ │
│ │ Port: 5000 │ │ Port: 8000 │ │ Port: 5432 │ │
│ └──────────────────┘ └──────────────────┘ └──────────────┘ │
│ │ │ │ │
│ ▼ ▼ ▼ │
│ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────┐ │
│ │ customers.json │ │ Data Ingestion │ │ Customer │ │
│ │ (20+ records) │ │ & Validation │ │ Tables │ │
│ └──────────────────┘ └──────────────────┘ └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘

text

### Data Flow
1. **Flask Mock Server** serves customer data from JSON file via REST API
2. **FastAPI Pipeline** fetches data from Flask with automatic pagination
3. **Upsert Operation** inserts new records or updates existing ones
4. **PostgreSQL** stores data persistently with ACID compliance
5. **REST APIs** provide query capabilities with pagination support

##  Features

### Core Features
- **Complete Containerization**: All services run in isolated Docker containers
- **Automatic Data Ingestion**: One-click ingestion from mock server to database
- **Upsert Logic**: Smart update/insert based on customer_id
- **Pagination Support**: Efficient data retrieval with page and limit parameters
- **Error Handling**: Comprehensive error handling with meaningful status codes
- **Health Checks**: Built-in health monitoring for all services

### Technical Features
- **Auto-pagination**: Automatically handles pagination when fetching from Flask
- **Connection Pooling**: SQLAlchemy connection pooling for database optimization
- **Batch Processing**: Commits every 50 records for optimal performance
- **API Documentation**: Auto-generated Swagger UI and ReDoc documentation
- **Volume Mounting**: Hot reload for development with mounted volumes

## Technology Stack

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| **Mock Server** | Flask | 2.3.3 | REST API serving customer data |
| **Pipeline** | FastAPI | 0.104.1 | Data ingestion and API layer |
| **Database** | PostgreSQL | 15 | Persistent data storage |
| **ORM** | SQLAlchemy | 2.0.23 | Database abstraction |
| **Container** | Docker | 20.10+ | Containerization |
| **Orchestration** | Docker Compose | 2.0+ | Multi-container management |

## Prerequisites

### Required Software
| Software | Minimum Version | Installation Link |
|----------|----------------|------------------|
| Docker Desktop | 20.10+ | [Download](https://www.docker.com/products/docker-desktop) |
| Docker Compose | 2.0+ | Included with Docker Desktop |
| Git | 2.30+ | [Download](https://git-scm.com/downloads) |
| curl | 7.68+ | Included in most OS |

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Linux
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk Space**: 2GB free space
- **CPU**: 2 cores minimum

### Verify Installation
```bash
# Check Docker
docker --version
# Expected: Docker version 20.10.xx

# Check Docker Compose
docker compose version
# Expected: Docker Compose version v2.xx.x

# Check Git (optional)
git --version
 Installation & Setup
Step 1: Clone the Repository
bash
# Clone the project
git clone https://github.com/Rahulritgithub/Backend_assisgnment.git

# Navigate to project directory
cd Rahul_Backend_Assessment

Rahul_Backend_Assessment/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── Dockerfile
│   ├── app.py
│   ├── requirements.txt
│   └── data/
│       └── customers.json
└── pipeline-service/
    ├── Dockerfile
    ├── main.py
    ├── database.py
    ├── requirements.txt
    ├── models/
    │   └── customer.py
    └── services/
        └── ingestion.py

# Check the file exists
ls -la mock-server/data/

# Verify JSON format
cat mock-server/data/customers.json | jq length
# Should return 20

# Build and start all containers
docker compose up -d --build

# Wait for services to initialize (approx. 30 seconds)
# Monitor startup logs
docker compose logs -f

# Check container status
docker compose ps

# Expected output:
# NAME                  STATUS
# customer_postgres     healthy
# flask_mock_server     running
# fastapi_pipeline      running

GET /api/health

{
  "status": "healthy",
  "service": "mock-server"
}

GET /api/customers?page={page}&limit={limit}

{
  "data": [
    {
      "customer_id": "CUST001",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@email.com",
      "phone": "+1234567890",
      "address": "123 Main St, New York, NY 10001",
      "date_of_birth": "1985-03-15",
      "account_balance": 12500.50,
      "created_at": "2023-01-15T10:30:00"
    }
  ],
  "total": 20,
  "page": 1,
  "limit": 10
}

GET /api/customers/{customer_id}

{
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@email.com",
  "phone": "+1234567890",
  "address": "123 Main St, New York, NY 10001",
  "date_of_birth": "1985-03-15",
  "account_balance": 12500.50,
  "created_at": "2023-01-15T10:30:00"
}

{
  "detail": "Customer not found"
}

POST /api/ingest

{
  "status": "success",
  "records_processed": 20,
  "message": "Successfully ingested 20 customers"
}

