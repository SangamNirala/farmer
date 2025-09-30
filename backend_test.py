#!/usr/bin/env python3
"""
Backend Testing for Digital Krishi Officer - Phase 4: Enhanced Prompt Engineering
Testing AI Intelligence Layer with Kerala-specific knowledge and context awareness
"""

import requests
import json
import time
from datetime import datetime
import os
from pathlib import Path

# Test Configuration
BASE_URL = "https://krishisahayak.preview.emergentagent.com/api"
TIMEOUT = 30

class KrishiBackendTester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name, status, details, response_data=None):
        """Log test results"""
        result = {
            "test_name": test_name,
            "status": status,
            "details": details,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        
        status_symbol = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{status_symbol} {test_name}: {details}")
        
        if response_data and status == "FAIL":
            print(f"   Response: {response_data}")
    
    def test_enhanced_text_query_malayalam(self):
        """Test Case 1: Enhanced Text Query with Malayalam and full context"""
        test_name = "Enhanced Text Query - Malayalam with Context"
        
        try:
            payload = {
                "query": "വാഴയിലെ ഇല പുള്ളി രോഗം എങ്ങനെ ചികിത്സിക്കാം?",
                "language": "malayalam",
                "context": {
                    "location": "Thrissur",
                    "crop": "Banana",
                    "season": "Monsoon"
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/query/ask",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '')
                
                # Verify response quality criteria
                checks = {
                    "Response in Malayalam": any(char in response_text for char in "അആഇഈഉഊഋഎഏഐഒഓഔകഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറ"),
                    "Mentions Sigatoka/ഇല പുള്ളി": "ഇല പുള്ളി" in response_text or "sigatoka" in response_text.lower(),
                    "Contains cost estimates (₹)": "₹" in response_text,
                    "Mentions Monsoon context": "monsoon" in response_text.lower() or "മൺസൂൺ" in response_text,
                    "Response length adequate": len(response_text) > 200,
                    "Contains actionable steps": any(word in response_text.lower() for word in ["step", "ചെയ്യുക", "നടപടി", "ഘട്ടം"])
                }
                
                passed_checks = sum(checks.values())
                total_checks = len(checks)
                
                if passed_checks >= 4:  # At least 4 out of 6 criteria
                    self.log_test(test_name, "PASS", 
                                f"Quality checks: {passed_checks}/{total_checks}. Response: {response_text[:100]}...")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Quality checks failed: {failed_checks}. Response: {response_text[:200]}...")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_enhanced_text_query_english(self):
        """Test Case 2: Enhanced Text Query with English and crop context"""
        test_name = "Enhanced Text Query - English with Context"
        
        try:
            payload = {
                "query": "What fertilizer should I use for coconut trees?",
                "language": "english",
                "context": {
                    "location": "Palakkad",
                    "crop": "Coconut",
                    "season": "Summer"
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/query/ask",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '')
                
                # Verify response quality criteria
                checks = {
                    "Mentions N:P:K ratio": any(term in response_text.lower() for term in ["n:p:k", "npk", "nitrogen", "phosphorus", "potassium"]),
                    "Includes Malayalam name": "തെങ്ങ്" in response_text,
                    "Summer-specific advice": "summer" in response_text.lower() or "water" in response_text.lower(),
                    "Contains cost estimates": "₹" in response_text or "cost" in response_text.lower(),
                    "Application frequency": any(term in response_text.lower() for term in ["month", "week", "frequency", "apply", "times"]),
                    "Response length adequate": len(response_text) > 150
                }
                
                passed_checks = sum(checks.values())
                total_checks = len(checks)
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"Quality checks: {passed_checks}/{total_checks}. Response: {response_text[:100]}...")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Quality checks failed: {failed_checks}. Response: {response_text[:200]}...")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_image_analysis_endpoint(self):
        """Test Image Analysis with Enhanced Prompt"""
        test_name = "Image Analysis with Enhanced Prompt"
        
        try:
            # Create a proper test image using PIL
            from PIL import Image
            import base64
            from io import BytesIO
            
            # Create a simple 100x100 green image (simulating a crop leaf)
            img = Image.new('RGB', (100, 100), color='green')
            buffer = BytesIO()
            img.save(buffer, format='JPEG')
            test_image_data = buffer.getvalue()
            
            files = {
                'image': ('test_crop.jpg', test_image_data, 'image/jpeg')
            }
            data = {
                'query': 'Analyze this crop image',
                'language': 'malayalam',
                'location': 'Thrissur',
                'crop': 'Banana',
                'season': 'Monsoon'
            }
            
            response = self.session.post(
                f"{self.base_url}/query/upload-image",
                files=files,
                data=data,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '')
                
                # Basic checks for image analysis
                checks = {
                    "Response exists": len(response_text) > 50,
                    "Contains query_id": 'query_id' in data,
                    "Has timestamp": 'timestamp' in data,
                    "Language field present": data.get('language') == 'malayalam'
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 3:
                    self.log_test(test_name, "PASS", 
                                f"Image analysis working. Response length: {len(response_text)}")
                else:
                    self.log_test(test_name, "FAIL", 
                                f"Missing required fields or inadequate response")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_query_history(self):
        """Test Query History Endpoint"""
        test_name = "Query History Retrieval"
        
        try:
            response = self.session.get(
                f"{self.base_url}/queries/history?limit=5",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                history = data.get('history', [])
                
                checks = {
                    "History array exists": isinstance(history, list),
                    "Count field present": 'count' in data,
                    "Has recent queries": len(history) > 0 if history else True  # OK if empty
                }
                
                # If we have history, check structure
                if history:
                    first_query = history[0]
                    checks.update({
                        "Query has ID": 'query_id' in first_query,
                        "Query has response": 'response' in first_query,
                        "Query has timestamp": 'timestamp' in first_query
                    })
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 3:
                    self.log_test(test_name, "PASS", 
                                f"History endpoint working. Found {len(history)} queries")
                else:
                    self.log_test(test_name, "FAIL", 
                                f"History structure issues: {checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_gemini_test_endpoint(self):
        """Test Enhanced Prompt via Test Endpoint"""
        test_name = "Test Endpoint with Enhanced Prompt"
        
        try:
            payload = {
                "query": "തെങ്ങിന് എത്ര വെള്ളം വേണം?",
                "language": "malayalam"
            }
            
            response = self.session.post(
                f"{self.base_url}/test/gemini/text",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '')
                
                # Verify enhanced response quality
                checks = {
                    "Response in Malayalam": any(char in response_text for char in "അആഇഈഉഊഋഎഏഐഒഓഔകഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറ"),
                    "Mentions water quantities": any(term in response_text for term in ["ലിറ്റർ", "L", "litre", "വെള്ളം"]),
                    "Seasonal considerations": any(term in response_text.lower() for term in ["season", "summer", "monsoon", "കാലാവസ്ഥ"]),
                    "Practical advice": len(response_text) > 100,
                    "Model used": data.get('model_used') == 'gemini-2.0-flash'
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"Enhanced prompt working. Quality: {passed_checks}/5")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Quality issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_api_connectivity(self):
        """Test basic API connectivity"""
        test_name = "API Connectivity Check"
        
        try:
            response = self.session.get(f"{self.base_url}/", timeout=10)
            
            if response.status_code == 200:
                self.log_test(test_name, "PASS", "API is accessible")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Connection failed: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests for Phase 4"""
        print("=" * 80)
        print("DIGITAL KRISHI OFFICER - PHASE 4 BACKEND TESTING")
        print("Testing: Enhanced Prompt Engineering & AI Intelligence Layer")
        print("=" * 80)
        
        # Test sequence
        self.test_api_connectivity()
        time.sleep(1)
        
        self.test_enhanced_text_query_malayalam()
        time.sleep(2)
        
        self.test_enhanced_text_query_english()
        time.sleep(2)
        
        self.test_image_analysis_endpoint()
        time.sleep(2)
        
        self.test_query_history()
        time.sleep(1)
        
        self.test_gemini_test_endpoint()
        
        # Summary
        print("\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['status'] == 'PASS')
        failed = sum(1 for result in self.test_results if result['status'] == 'FAIL')
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if failed > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if result['status'] == 'FAIL':
                    print(f"  ❌ {result['test_name']}: {result['details']}")
        
        return passed, failed, total

if __name__ == "__main__":
    tester = KrishiBackendTester()
    passed, failed, total = tester.run_all_tests()
    
    # Exit with appropriate code
    exit(0 if failed == 0 else 1)