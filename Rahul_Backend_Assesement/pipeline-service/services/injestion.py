import requests
from sqlalchemy.orm import Session
from models.customer import Customer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fetch_all_customers_from_flask(base_url="http://mock-server:5000"):
    """Fetch all customers from Flask API with pagination handling"""
    all_customers = []
    page = 1
    limit = 100  # Fetch 100 records at a time
    
    while True:
        try:
            # Fetch a page of customers
            response = requests.get(
                f"{base_url}/api/customers",
                params={"page": page, "limit": limit},
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            customers = data.get("data", [])
            
            if not customers:
                break
                
            all_customers.extend(customers)
            
            # Check if we've fetched all pages
            if len(all_customers) >= data.get("total", 0):
                break
                
            page += 1
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching customers from Flask: {e}")
            raise Exception(f"Failed to fetch customers from Flask API: {str(e)}")
    
    logger.info(f"Fetched {len(all_customers)} customers from Flask API")
    return all_customers

def upsert_customers(db: Session, customers_data):
    """Upsert customers into database (update if exists, insert if not)"""
    processed_count = 0
    
    for customer_data in customers_data:
        try:
            # Check if customer exists
            existing_customer = db.query(Customer).filter(
                Customer.customer_id == customer_data["customer_id"]
            ).first()
            
            if existing_customer:
                # Update existing customer
                for key, value in customer_data.items():
                    setattr(existing_customer, key, value)
                logger.info(f"Updated customer: {customer_data['customer_id']}")
            else:
                # Create new customer
                new_customer = Customer(**customer_data)
                db.add(new_customer)
                logger.info(f"Inserted customer: {customer_data['customer_id']}")
            
            processed_count += 1
            
            # Commit every 50 records to avoid large transactions
            if processed_count % 50 == 0:
                db.commit()
                
        except Exception as e:
            logger.error(f"Error processing customer {customer_data.get('customer_id', 'unknown')}: {e}")
            db.rollback()
            raise
    
    # Final commit for remaining records
    db.commit()
    logger.info(f"Successfully processed {processed_count} customers")
    return processed_count

async def ingest_all_customers(db: Session, flask_url="http://mock-server:5000"):
    """Main ingestion function"""
    try:
        # Fetch all customers from Flask
        customers = fetch_all_customers_from_flask(flask_url)
        
        if not customers:
            logger.warning("No customers found to ingest")
            return 0
        
        # Upsert into database
        processed = upsert_customers(db, customers)
        
        return processed
        
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise