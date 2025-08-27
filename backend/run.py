#!/usr/bin/env python3
"""
Development server runner for AI Quiz Generator
"""

import os
import sys
from app import app

if __name__ == '__main__':
    # Ensure we're in the right directory
    if not os.path.exists('app.py'):
        print("Error: Please run this script from the backend directory")
        sys.exit(1)
    
    # Create necessary directories
    os.makedirs('static/uploads', exist_ok=True)
    os.makedirs('static/temp', exist_ok=True)
    
    print("🚀 Starting AI Quiz Generator Backend...")
    print("📁 Upload directory: static/uploads")
    print("🌐 Server will be available at: http://localhost:5000")
    print("📝 API Documentation: http://localhost:5000/")
    print("\n" + "="*50)
    
    # Run the Flask development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True
    )
