# Customer Data Pipeline

A complete data pipeline with Flask mock server, FastAPI ingestion service, and PostgreSQL database.

## Architecture

- **Flask Mock Server**: Serves customer data from JSON file
- **FastAPI Pipeline**: Ingests data from Flask and stores in PostgreSQL
- **PostgreSQL**: Persistent data storage

## Prerequisites

- Docker and Docker Compose
- curl (for testing)

## Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd project-root