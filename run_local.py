#!/usr/bin/env python3
"""
Local development runner for Government Service Navigator
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check for required environment variables
if not os.getenv('GOOGLE_API_KEY'):
    print("Error: GOOGLE_API_KEY environment variable is required")
    print("Please set it in your .env file or environment")
    sys.exit(1)

# Import and run the app
from app import app

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    print(f"Starting Government Service Navigator on port {port}")
    print(f"Debug mode: {debug}")
    print(f"Access the application at: http://localhost:{port}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)