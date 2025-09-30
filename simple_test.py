#!/usr/bin/env python3
import requests
import json
from datetime import datetime

BASE_URL = "https://agribase.preview.emergentagent.com/api"

class SimpleKBTester:
    def __init__(self):
        self.session = requests.Session()
        
    def log_test(self, test_name, status, details):
        status_symbol = "✅" if status == "PASS" else "❌"
        print(f"{status_symbol} {test_name}: {details}")
    
    def test_create_knowledge_entry(self):
        """Test Case: POST /api/knowledge/entry - Create test entry"""
        test_name = "Create Knowledge Entry"
        
        try:
            payload = {
                "category": "pest",
                "crop": "Coconut",
                "topic": "Red Palm Weevil",
                "malayalam_name": "ചെങ്കണ്ണൻ",
                "symptoms": ["Holes in trunk", "Frass near trunk base", "Wilting of crown"],
                "treatments": {
                    "organic": ["Neem oil application", "Pheromone traps"],
                    "chemical": ["Chlorpyrifos 20% EC @ 2ml/L"]
                },
                "cost_range": "₹300-800",
                "season_specific": {
                    "monsoon": "More active in monsoon, check weekly",
                    "summer": "Apply preventive measures"
                },
                "district_specific": {
                    "Thrissur": "High prevalence area, extra vigilance needed"
                },
                "status": "approved"
            }
            
            print(f"Sending request to: {BASE_URL}/knowledge/entry")
            print(f"Payload: {json.dumps(payload, indent=2)}")
            
            response = self.session.post(
                f"{BASE_URL}/knowledge/entry",
                json=payload,
                timeout=30
            )
            
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Response data type: {type(data)}")
                print(f"Response keys: {data.keys() if isinstance(data, dict) else 'Not a dict'}")
                
                checks = {
                    "Returns entry_id": bool('entry_id' in data and data['entry_id']),
                    "Returns message": bool('message' in data),
                    "Returns entry data": bool('entry' in data),
                    "Entry ID is UUID": bool(len(data.get('entry_id', '')) > 30),
                    "Entry has all fields": bool(all(field in data.get('entry', {}) for field in ['category', 'crop', 'topic', 'malayalam_name']))
                }
                
                print(f"Checks: {checks}")
                passed_checks = sum(checks.values())
                print(f"Passed checks: {passed_checks}")
                print(f"About to check if passed_checks >= 4")
                
                if passed_checks >= 4:
                    print("Inside the success block")
                    # Store entry_id for subsequent tests
                    self.test_entry_id = data['entry_id']
                    print(f"Entry ID: {data['entry_id']}")
                    print(f"Entry ID type: {type(data['entry_id'])}")
                    
                    print("About to create entry_preview")
                    # This is the line that might be causing issues
                    entry_preview = str(data['entry_id'])[:8] if data['entry_id'] else "unknown"
                    print(f"Entry preview: {entry_preview}")
                    
                    print("About to call log_test")
                    self.log_test(test_name, "PASS", 
                                f"Knowledge entry created successfully. ID: {entry_preview}...")
                    print("log_test completed")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Creation issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"Exception occurred: {str(e)}")
            import traceback
            traceback.print_exc()
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")

if __name__ == "__main__":
    tester = SimpleKBTester()
    tester.test_create_knowledge_entry()