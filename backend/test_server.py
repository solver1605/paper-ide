#!/usr/bin/env python3
"""Quick test to verify server can start"""

import sys
import os
from dotenv import load_dotenv

def test_server_startup():
    """Test that the server can start without errors"""
    print("🚀 Testing Server Startup")
    print("=" * 40)
    
    try:
        # Load environment
        load_dotenv()
        print("✅ Environment loaded")
        
        # Import the app
        from app.main import app
        print("✅ FastAPI app imported successfully")
        
        # Test that the app has routes
        routes = [route.path for route in app.routes]
        print(f"✅ Found {len(routes)} routes: {routes[:3]}...")
        
        # Test a simple route
        from fastapi.testclient import TestClient
        client = TestClient(app)
        response = client.get("/")
        
        if response.status_code == 200:
            print("✅ Root endpoint responds correctly")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Server startup failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if test_server_startup():
        print("\n🎉 Server startup test PASSED!")
        print("Your Paper IDE backend is ready to run!")
        print("\nTo start the server:")
        print("  source venv/bin/activate.fish")
        print("  uvicorn app.main:app --reload --port 8000")
    else:
        print("\n❌ Server startup test FAILED!")
        print("Please check the errors above.")
        sys.exit(1)
