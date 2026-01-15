#!/usr/bin/env python3
"""
saiAI Integration Test Script
Tests the connection between frontend and backend
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:8080"

def test_backend():
    """Test backend API endpoints"""
    print("=" * 50)
    print("saiAI Backend Integration Test")
    print("=" * 50)
    
    # Test 1: Root endpoint
    print("\n[1] Testing root endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        data = response.json()
        print(f"    Status: {data.get('status')}")
        print(f"    Message: {data.get('message')}")
        print(f"    Tagline: {data.get('tagline')}")
        print("    [PASS] Root endpoint is working")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 2: Health check
    print("\n[2] Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        data = response.json()
        print(f"    Status: {data.get('status')}")
        print(f"    Service: {data.get('service')}")
        print(f"    Version: {data.get('version')}")
        print("    [PASS] Health endpoint is working")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 3: API routes
    print("\n[3] Testing API routes...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/", timeout=5)
        data = response.json()
        print(f"    Message: {data.get('message')}")
        print("    [PASS] API routes are working")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 4: Auth endpoints exist
    print("\n[4] Testing auth endpoints...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/auth/register", timeout=5)
        if response.status_code in [200, 201, 405, 422]:
            print("    [PASS] Auth endpoints exist")
        else:
            print(f"    [WARN] Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 5: Videos endpoints exist
    print("\n[5] Testing videos endpoints...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/videos/", timeout=5)
        if response.status_code in [200, 201, 401, 405, 422]:
            print("    [PASS] Videos endpoints exist")
        else:
            print(f"    [WARN] Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 6: Advanced search endpoints exist
    print("\n[6] Testing advanced search endpoints...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/advanced/search", timeout=5)
        if response.status_code in [200, 201, 401, 405, 422]:
            print("    [PASS] Advanced search endpoints exist")
        else:
            print(f"    [WARN] Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 7: Performance endpoints exist
    print("\n[7] Testing performance endpoints...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/performance/metrics", timeout=5)
        if response.status_code in [200, 201, 401, 405, 422]:
            print("    [PASS] Performance endpoints exist")
        else:
            print(f"    [WARN] Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    # Test 8: WebSocket endpoint exists
    print("\n[8] Testing WebSocket endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/advanced/ws/test-search", timeout=5)
        if response.status_code in [200, 400, 401, 403, 405, 426]:
            print("    [PASS] WebSocket endpoint exists (upgrade required)")
        else:
            print(f"    [WARN] Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False
    
    return True

def test_frontend():
    """Test frontend is accessible"""
    print("\n" + "=" * 50)
    print("saiAI Frontend Status")
    print("=" * 50)
    
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.status_code == 200:
            print(f"    Frontend URL: {FRONTEND_URL}")
            print(f"    Status: Running")
            print(f"    Content Length: {len(response.content)} bytes")
            print("    [PASS] Frontend is accessible")
            return True
        else:
            print(f"    [FAIL] Unexpected status: {response.status_code}")
            return False
    except Exception as e:
        print(f"    [FAIL] Error: {e}")
        return False

def main():
    """Run all integration tests"""
    print("\n")
    print("╔" + "═" * 48 + "╗")
    print("║" + " " * 10 + "saiAI Integration Test" + " " * 13 + "║")
    print("╚" + "═" * 48 + "╝")
    print()
    
    backend_ok = test_backend()
    frontend_ok = test_frontend()
    
    print("\n" + "=" * 50)
    print("Summary")
    print("=" * 50)
    print(f"Backend: {'[PASS]' if backend_ok else '[FAIL]'}")
    print(f"Frontend: {'[PASS]' if frontend_ok else '[FAIL]'}")
    
    if backend_ok and frontend_ok:
        print("\n[saiAI] All systems operational!")
        print("\nAccess Points:")
        print(f"  - Frontend: {FRONTEND_URL}")
        print(f"  - Backend API: {BASE_URL}")
        print(f"  - API Documentation: {BASE_URL}/docs")
        return 0
    else:
        print("\n[saiAI] Some systems need attention")
        return 1

if __name__ == "__main__":
    sys.exit(main())
