import json
import os
from flask import Flask, request, jsonify, abort
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Load customers from JSON file
def load_customers():
    try:
        # Use absolute path to ensure file is found
        file_path = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError as e:
        print(f"Error loading customers.json: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []

# Convert customer to response format
def format_customer(customer):
    return {
        "customer_id": customer["customer_id"],
        "first_name": customer["first_name"],
        "last_name": customer["last_name"],
        "email": customer["email"],
        "phone": customer["phone"],
        "address": customer["address"],
        "date_of_birth": customer["date_of_birth"],
        "account_balance": customer["account_balance"],
        "created_at": customer["created_at"]
    }

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "mock-server"
    }), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Get paginated list of customers"""
    try:
        customers = load_customers()
        
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        # Validate parameters
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        if limit > 100:
            limit = 100
            
        # Calculate pagination
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        
        # Get paginated data
        paginated_customers = customers[start_idx:end_idx]
        
        # Format response
        formatted_customers = [format_customer(c) for c in paginated_customers]
        
        return jsonify({
            "data": formatted_customers,
            "total": len(customers),
            "page": page,
            "limit": limit
        }), 200
        
    except Exception as e:
        print(f"Error in get_customers: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get single customer by ID"""
    try:
        customers = load_customers()
        
        # Find customer by ID
        customer = next((c for c in customers if c["customer_id"] == customer_id), None)
        
        if not customer:
            abort(404, description="Customer not found")
        
        return jsonify(format_customer(customer)), 200
        
    except Exception as e:
        if hasattr(e, 'code') and e.code == 404:
            abort(404, description="Customer not found")
        print(f"Error in get_customer: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Bind to all interfaces and use port 5000
    app.run(host='0.0.0.0', port=5000, debug=False)