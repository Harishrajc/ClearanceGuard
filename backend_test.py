"""
ClearanceGuard Engine Backend API Tests
Tests all endpoints including LLM-backed simulate and voice
"""
import requests
import sys
import time
from datetime import datetime

BASE_URL = "https://user-friendly-design-3.preview.emergentagent.com/api"

class ClearanceGuardTester:
    def __init__(self):
        self.tests_run = 0
        self.tests_passed = 0
        self.tests_failed = 0
        self.failed_tests = []

    def test(self, name, method, endpoint, expected_status, data=None, timeout=30, allow_awaiting_keys=False):
        """Run a single API test"""
        url = f"{BASE_URL}{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        self.tests_run += 1
        print(f"\n{'='*60}")
        print(f"Test {self.tests_run}: {name}")
        print(f"{'='*60}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            
            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                print(f"✅ PASSED - Status: {response.status_code}")
                try:
                    resp_json = response.json()
                    # Check for awaiting_keys if allowed
                    if allow_awaiting_keys and isinstance(resp_json, dict) and resp_json.get('awaiting_keys'):
                        print(f"   ℹ️  Awaiting keys (expected): {resp_json.get('message', 'Keys not configured')}")
                    return True, resp_json
                except:
                    return True, {}
            else:
                self.tests_failed += 1
                self.failed_tests.append(name)
                print(f"❌ FAILED - Expected {expected_status}, got {response.status_code}")
                try:
                    print(f"   Response: {response.text[:200]}")
                except:
                    pass
                return False, {}
                
        except requests.exceptions.Timeout:
            self.tests_failed += 1
            self.failed_tests.append(name)
            print(f"❌ FAILED - Request timeout after {timeout}s")
            return False, {}
        except Exception as e:
            self.tests_failed += 1
            self.failed_tests.append(name)
            print(f"❌ FAILED - Error: {str(e)}")
            return False, {}

    def print_summary(self):
        print(f"\n{'='*60}")
        print(f"TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total tests: {self.tests_run}")
        print(f"✅ Passed: {self.tests_passed}")
        print(f"❌ Failed: {self.tests_failed}")
        print(f"Success rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.failed_tests:
            print(f"\nFailed tests:")
            for test in self.failed_tests:
                print(f"  - {test}")
        
        return 0 if self.tests_failed == 0 else 1


def main():
    tester = ClearanceGuardTester()
    
    print("="*60)
    print("ClearanceGuard Engine Backend API Tests")
    print("="*60)
    
    # 1. Root endpoint
    tester.test("Root endpoint", "GET", "/", 200)
    
    # 2. Config endpoint
    success, config = tester.test("Config endpoint", "GET", "/config", 200)
    if success:
        print(f"   Razorpay ready: {config.get('razorpay_ready', False)}")
        print(f"   Resend ready: {config.get('resend_ready', False)}")
    
    # 3. Stats endpoint
    success, stats = tester.test("Stats endpoint", "GET", "/stats", 200)
    if success:
        print(f"   Total shipments: {stats.get('total_shipments', 0)}")
        print(f"   At risk: {stats.get('at_risk', 0)}")
        print(f"   Avg hold probability: {stats.get('avg_hold_probability', 0)}")
        print(f"   Cost avoided: ₹{stats.get('cost_avoided_inr', 0)}")
        
        # Verify we have 12 seeded shipments
        if stats.get('total_shipments') != 12:
            print(f"   ⚠️  Expected 12 shipments, got {stats.get('total_shipments')}")
    
    # 4. List all shipments
    success, shipments = tester.test("List all shipments", "GET", "/shipments", 200)
    if success and isinstance(shipments, list):
        print(f"   Retrieved {len(shipments)} shipments")
    
    # 5. Filter shipments by status
    success, filtered = tester.test("Filter shipments by status=Draft", "GET", "/shipments?status=Draft", 200)
    if success and isinstance(filtered, list):
        print(f"   Retrieved {len(filtered)} Draft shipments")
    
    # 6. Filter shipments by risk
    success, filtered = tester.test("Filter shipments by risk=high", "GET", "/shipments?risk=high", 200)
    if success and isinstance(filtered, list):
        print(f"   Retrieved {len(filtered)} high-risk shipments")
    
    # 7. Get specific shipment (shp-0042 - the hero shipment with all contradictions)
    success, ship = tester.test("Get shipment shp-0042", "GET", "/shipments/shp-0042", 200)
    if success:
        print(f"   Shipment ref: {ship.get('ref')}")
        print(f"   HS code: {ship.get('hs_code')}")
        print(f"   Contradictions: {len(ship.get('contradictions', []))}")
        print(f"   Documents: {len(ship.get('documents', []))}")
    
    # 8. Get shipment shp-0044 (unit mismatch only - auto-fixable)
    success, ship_044 = tester.test("Get shipment shp-0044", "GET", "/shipments/shp-0044", 200)
    if success:
        print(f"   Shipment ref: {ship_044.get('ref')}")
        print(f"   Contradictions: {len(ship_044.get('contradictions', []))}")
    
    # 9. Simulate shp-0042 (LLM-backed, may take up to 15s)
    print("\n⏳ Running LLM simulation (may take up to 20s)...")
    success, sim = tester.test("Simulate shp-0042", "POST", "/simulate", 200, 
                               data={"shipment_id": "shp-0042"}, timeout=25)
    if success:
        print(f"   Score: {sim.get('score')}/100")
        print(f"   Band: {sim.get('band')}")
        print(f"   Summary: {sim.get('summary', '')[:100]}...")
        print(f"   Reasons: {len(sim.get('reasons', []))} items")
        print(f"   Checklist: {len(sim.get('checklist', []))} items")
        print(f"   Contradictions: {len(sim.get('contradictions', []))} items")
    
    # 10. Approve fix for shp-0044 (unit_mismatch - should work)
    success, fix_result = tester.test("Approve fix for shp-0044 (unit_mismatch)", "POST", "/approve-fix", 200,
                                      data={"shipment_id": "shp-0044", "fix_id": "unit_mismatch"})
    if success:
        print(f"   Status: {fix_result.get('status')}")
        print(f"   New hold probability: {fix_result.get('hold_probability')}")
        print(f"   New risk band: {fix_result.get('risk_band')}")
    
    # 11. Try to approve fix for non-auto-fixable (should return 400)
    success, _ = tester.test("Approve fix for non-auto-fixable (should fail)", "POST", "/approve-fix", 400,
                            data={"shipment_id": "shp-0042", "fix_id": "missing_certificate"})
    
    # 12. Get graph (initial state)
    success, graph = tester.test("Get graph", "GET", "/graph", 200)
    if success:
        initial_nodes = len(graph.get('nodes', []))
        initial_edges = len(graph.get('edges', []))
        print(f"   Nodes: {initial_nodes}")
        print(f"   Edges: {initial_edges}")
    
    # 13. Record outcome for shp-0042 (Cleared)
    success, outcome_result = tester.test("Record outcome for shp-0042 (Cleared)", "POST", "/outcome", 200,
                                         data={"shipment_id": "shp-0042", "actual_result": "Cleared", "reason": "Test outcome"})
    if success:
        print(f"   Added nodes: {len(outcome_result.get('added_nodes', []))}")
        print(f"   Added edges: {len(outcome_result.get('added_edges', []))}")
        print(f"   Cost avoided: ₹{outcome_result.get('cost_avoided_inr', 0)}")
    
    # 14. Get graph again (should have grown)
    success, graph_after = tester.test("Get graph after outcome", "GET", "/graph", 200)
    if success:
        new_nodes = len(graph_after.get('nodes', []))
        new_edges = len(graph_after.get('edges', []))
        print(f"   Nodes: {new_nodes} (was {initial_nodes})")
        print(f"   Edges: {new_edges} (was {initial_edges})")
        if new_nodes > initial_nodes:
            print(f"   ✅ Graph grew by {new_nodes - initial_nodes} nodes")
        else:
            print(f"   ⚠️  Graph did not grow")
    
    # 15. Voice endpoint (LLM-backed)
    print("\n⏳ Testing voice endpoint (LLM, may take up to 20s)...")
    success, voice_result = tester.test("Voice endpoint for shp-0042", "POST", "/voice", 200,
                                       data={"shipment_id": "shp-0042", "question": "What is the hold risk for this shipment?"}, 
                                       timeout=25)
    if success:
        answer = voice_result.get('answer', '')
        print(f"   Answer: {answer[:150]}...")
    
    # 16. Pricing endpoint
    success, pricing = tester.test("Pricing endpoint", "GET", "/pricing", 200)
    if success:
        print(f"   Tiers: {len(pricing.get('tiers', []))}")
        print(f"   Razorpay ready: {pricing.get('razorpay_ready', False)}")
    
    # 17. Create payment order (should return awaiting_keys=true)
    success, order = tester.test("Create payment order (awaiting keys)", "POST", "/payments/order", 200,
                                data={"tier_id": "per-container"}, allow_awaiting_keys=True)
    if success:
        if order.get('awaiting_keys'):
            print(f"   ✅ Correctly returns awaiting_keys=true")
        else:
            print(f"   ⚠️  Expected awaiting_keys=true")
    
    # 18. Email log (should be empty or have entries)
    success, email_log = tester.test("Email log", "GET", "/email/log", 200)
    if success and isinstance(email_log, list):
        print(f"   Email log entries: {len(email_log)}")
    
    # 19. Send email (should return awaiting_keys=true)
    success, email_result = tester.test("Send email (awaiting keys)", "POST", "/email/send", 200,
                                       data={
                                           "recipient_email": "test@example.com",
                                           "subject": "Test email",
                                           "html_content": "<p>Test</p>",
                                           "shipment_id": "shp-0042"
                                       }, allow_awaiting_keys=True)
    if success:
        if email_result.get('awaiting_keys'):
            print(f"   ✅ Correctly returns awaiting_keys=true")
            print(f"   Log entry created: {email_result.get('log', {}).get('id', 'N/A')}")
        else:
            print(f"   ⚠️  Expected awaiting_keys=true")
    
    # 20. Email log after send (should have new entry)
    success, email_log_after = tester.test("Email log after send", "GET", "/email/log", 200)
    if success and isinstance(email_log_after, list):
        print(f"   Email log entries: {len(email_log_after)}")
        if len(email_log_after) > len(email_log):
            print(f"   ✅ New entry added to log")
    
    # 21. Integrations endpoint
    success, integrations = tester.test("Integrations endpoint", "GET", "/integrations", 200)
    if success:
        print(f"   REST endpoints: {len(integrations.get('rest_endpoints', []))}")
        print(f"   MCP tools: {len(integrations.get('mcp_tools', []))}")
    
    # Print final summary
    return tester.print_summary()


if __name__ == "__main__":
    sys.exit(main())
