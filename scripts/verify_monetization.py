#!/usr/bin/env python3
"""
🦅 Falcon Finance - Verification Script

Run this script AFTER deploying the stack to verify that all services
are running and communicating correctly.
"""

import sys
import time
import requests
from pprint import pprint

SERVICES = {
    "API Gateway": "http://localhost:8010",
    "Billing": "http://localhost:8011",
    "Alerts": "http://localhost:8012",
    "Dashboard": "http://localhost:8002",
    "Landing Page": "http://localhost:8080",
}

def check_health():
    print("\n🏥 Checking Service Health...")
    all_healthy = True
    
    for name, url in SERVICES.items():
        health_url = f"{url}/health"
        if name == "Landing Page":
            health_url = url # Landing page just returns HTML 200
            
        try:
            resp = requests.get(health_url, timeout=2)
            if resp.status_code == 200:
                print(f"   ✅ {name:<15} OK")
            else:
                print(f"   ❌ {name:<15} Returned {resp.status_code}")
                all_healthy = False
        except requests.exceptions.ConnectionError:
            print(f"   ❌ {name:<15} Connection Refused (is it running?)")
            all_healthy = False
        except Exception as e:
            print(f"   ❌ {name:<15} Error: {e}")
            all_healthy = False
            
    return all_healthy

def check_endpoints():
    print("\n🔍 Checking Public Endpoints...")
    
    # Check Plans
    try:
        resp = requests.get("http://localhost:8010/plans")
        if resp.status_code == 200:
            plans = resp.json().get("plans", {})
            print(f"   ✅ Gateway Plans: Found {len(plans)} plans")
        else:
            print(f"   ❌ Gateway Plans: Failed ({resp.status_code})")
    except Exception as e:
        print(f"   ❌ Gateway Plans: Error {e}")

    # Check Whoami with invalid key
    try:
        resp = requests.get("http://localhost:8010/whoami", headers={"X-API-Key": "invalid"})
        if resp.status_code == 403:
            print("   ✅ Gateway Auth: Correctly rejected invalid key")
        else:
            print(f"   ❌ Gateway Auth: Unexpected status {resp.status_code} for invalid key")
    except Exception:
        pass

def main():
    print("🦅 Falcon Finance Verification")
    print("==============================")
    
    if not check_health():
        print("\n⚠️  Some services are unhealthy. Check 'docker-compose logs'.")
        sys.exit(1)
        
    check_endpoints()
    
    print("\n🎉 Stack looks healthy!")
    print("   Next step: Run the full integration test or try the UI.")

if __name__ == "__main__":
    main()
