from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from database import engine, get_db
from models.customer import Customer
from services.injestion import ingest_all_customers

# Create tables
Customer.metadata.create_all(bind=engine)

app = FastAPI(title="Customer Data Pipeline", version="1.0.0")
logger = logging.getLogger(__name__)

@app.get("/")
def root():
    return {
        "service": "Customer Data Pipeline",
        "endpoints": [
            "POST /api/ingest - Ingest data from Flask",
            "GET /api/customers - Get paginated customers",
            "GET /api/customers/{id} - Get customer by ID"
        ]
    }

@app.post("/api/ingest")
async def ingest_data(db: Session = Depends(get_db)):
    """Ingest all customers from Flask API into PostgreSQL"""
    try:
        processed_count = await ingest_all_customers(db)
        return {
            "status": "success",
            "records_processed": processed_count,
            "message": f"Successfully ingested {processed_count} customers"
        }
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to ingest data: {str(e)}"
        )

@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Get paginated list of customers from database"""
    try:
        # Calculate offset
        offset = (page - 1) * limit
        
        # Get total count
        total = db.query(Customer).count()
        
        # Get paginated customers
        customers = db.query(Customer).offset(offset).limit(limit).all()
        
        # Format response
        return {
            "data": [customer.to_dict() for customer in customers],
            "total": total,
            "page": page,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"Error fetching customers: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch customers: {str(e)}"
        )

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """Get single customer by ID"""
    try:
        customer = db.query(Customer).filter(
            Customer.customer_id == customer_id
        ).first()
        
        if not customer:
            raise HTTPException(
                status_code=404,
                detail=f"Customer with ID {customer_id} not found"
            )
        
        return customer.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching customer {customer_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch customer: {str(e)}"
        )

@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "pipeline-service"
    }