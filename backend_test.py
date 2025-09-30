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
BASE_URL = "https://admin-analytics-11.preview.emergentagent.com/api"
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
    
    # ============================================
    # MULTI-TURN CONVERSATION TESTS
    # ============================================
    
    def test_create_session(self):
        """Test Case: Create Session (HIGH PRIORITY)"""
        test_name = "Create Session"
        
        try:
            payload = {
                "language": "malayalam",
                "context": {
                    "location": "Thrissur",
                    "crop": "Banana",
                    "season": "Monsoon"
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/conversation/session",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify response structure
                checks = {
                    "Returns session_id": 'session_id' in data and data['session_id'],
                    "Returns created_at": 'created_at' in data,
                    "Returns language": data.get('language') == 'malayalam',
                    "Returns message_count": data.get('message_count') == 0,
                    "Session ID is UUID format": len(data.get('session_id', '')) > 30
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    # Store session_id for subsequent tests
                    self.test_session_id = data['session_id']
                    session_preview = str(data['session_id'])[:8] if data['session_id'] else "unknown"
                    self.log_test(test_name, "PASS", 
                                f"Session created successfully. ID: {session_preview}...")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Missing fields: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_multi_turn_conversation(self):
        """Test Case: Multi-Turn Conversation (CRITICAL)"""
        test_name = "Multi-Turn Conversation"
        
        if not hasattr(self, 'test_session_id'):
            self.log_test(test_name, "FAIL", "No session_id available from previous test")
            return
        
        try:
            # First Query
            first_payload = {
                "query": "വാഴയിലെ ഇല പുള്ളി രോഗം എന്താണ്?",
                "language": "malayalam",
                "context": {
                    "location": "Thrissur",
                    "crop": "Banana",
                    "season": "Monsoon"
                }
            }
            
            first_response = self.session.post(
                f"{self.base_url}/conversation/ask?session_id={self.test_session_id}",
                json=first_payload,
                timeout=TIMEOUT
            )
            
            if first_response.status_code != 200:
                self.log_test(test_name, "FAIL", f"First query failed: HTTP {first_response.status_code}")
                return
            
            first_data = first_response.json()
            first_response_text = first_data.get('response', '')
            
            # Wait a moment before second query
            time.sleep(2)
            
            # Follow-up Query (SAME session_id)
            followup_payload = {
                "query": "എങ്ങനെ ചികിത്സിക്കാം?",
                "language": "malayalam",
                "context": {
                    "location": "Thrissur",
                    "crop": "Banana",
                    "season": "Monsoon"
                }
            }
            
            followup_response = self.session.post(
                f"{self.base_url}/conversation/ask?session_id={self.test_session_id}",
                json=followup_payload,
                timeout=TIMEOUT
            )
            
            if followup_response.status_code == 200:
                followup_data = followup_response.json()
                followup_response_text = followup_data.get('response', '')
                
                # Verify conversation context
                checks = {
                    "First query mentions Sigatoka": "ഇല പുള്ളി" in first_response_text or "sigatoka" in first_response_text.lower(),
                    "Follow-up understands context": not any(word in followup_response_text.lower() for word in ["which disease", "what disease", "എന്ത് രോഗം"]),
                    "Follow-up provides treatment": any(word in followup_response_text for word in ["ചികിത്സ", "treatment", "spray", "medicine", "മരുന്ന്"]),
                    "Both responses in Malayalam": any(char in first_response_text for char in "അആഇഈഉഊഋഎഏഐഒഓഔകഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറ") and any(char in followup_response_text for char in "അആഇഈഉഊഋഎഏഐഒഓഔകഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറ"),
                    "Adequate response lengths": len(first_response_text) > 100 and len(followup_response_text) > 100
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"Context memory working! Checks: {passed_checks}/5. Follow-up: {followup_response_text[:100]}...")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Context issues: {failed_checks}. Follow-up: {followup_response_text[:150]}...")
            else:
                self.log_test(test_name, "FAIL", f"Follow-up query failed: HTTP {followup_response.status_code}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_session_history(self):
        """Test Case: Get Session History"""
        test_name = "Get Session History"
        
        if not hasattr(self, 'test_session_id'):
            self.log_test(test_name, "FAIL", "No session_id available from previous test")
            return
        
        try:
            response = self.session.get(
                f"{self.base_url}/conversation/session/{self.test_session_id}",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                messages = data.get('messages', [])
                
                checks = {
                    "Returns session_id": data.get('session_id') == self.test_session_id,
                    "Has messages array": isinstance(messages, list),
                    "Has multiple messages": len(messages) >= 2,  # At least user + assistant from previous test
                    "Messages have structure": all('role' in msg and 'content' in msg and 'timestamp' in msg for msg in messages) if messages else False,
                    "Has session metadata": all(field in data for field in ['created_at', 'updated_at', 'language']),
                    "Messages in chronological order": len(messages) >= 2 and messages[0].get('timestamp') <= messages[1].get('timestamp') if messages else True
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"History retrieved successfully. {len(messages)} messages found")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"History structure issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_context_memory_extended(self):
        """Test Case: Context Memory Test (MOST IMPORTANT) - 3+ turns"""
        test_name = "Extended Context Memory (3+ turns)"
        
        try:
            # Create new session for this test
            session_payload = {
                "language": "english",
                "context": {
                    "location": "Palakkad",
                    "crop": "Coconut",
                    "season": "Summer"
                }
            }
            
            session_response = self.session.post(
                f"{self.base_url}/conversation/session",
                json=session_payload,
                timeout=TIMEOUT
            )
            
            if session_response.status_code != 200:
                self.log_test(test_name, "FAIL", "Failed to create test session")
                return
            
            session_id = session_response.json()['session_id']
            
            # Query 1: Initial context setting
            query1 = {
                "query": "I'm growing coconut in Palakkad. Summer season. How much water?",
                "language": "english",
                "context": {
                    "location": "Palakkad",
                    "crop": "Coconut",
                    "season": "Summer"
                }
            }
            
            response1 = self.session.post(
                f"{self.base_url}/conversation/ask?session_id={session_id}",
                json=query1,
                timeout=TIMEOUT
            )
            
            time.sleep(2)
            
            # Query 2: Should remember coconut context
            query2 = {
                "query": "What about fertilizer?",
                "language": "english"
            }
            
            response2 = self.session.post(
                f"{self.base_url}/conversation/ask?session_id={session_id}",
                json=query2,
                timeout=TIMEOUT
            )
            
            time.sleep(2)
            
            # Query 3: Should remember coconut fertilizer context
            query3 = {
                "query": "How much does it cost?",
                "language": "english"
            }
            
            response3 = self.session.post(
                f"{self.base_url}/conversation/ask?session_id={session_id}",
                json=query3,
                timeout=TIMEOUT
            )
            
            if all(r.status_code == 200 for r in [response1, response2, response3]):
                resp1_text = response1.json().get('response', '')
                resp2_text = response2.json().get('response', '')
                resp3_text = response3.json().get('response', '')
                
                checks = {
                    "Query 1 mentions water/coconut": any(word in resp1_text.lower() for word in ["water", "coconut", "litre", "gallon"]),
                    "Query 2 knows coconut context": any(word in resp2_text.lower() for word in ["coconut", "palm", "തെങ്ങ്"]) and "fertilizer" in resp2_text.lower(),
                    "Query 3 knows fertilizer context": any(word in resp3_text.lower() for word in ["fertilizer", "cost", "price", "₹", "rupee"]),
                    "No context repetition needed": not any(phrase in resp2_text.lower() for phrase in ["which crop", "what crop", "which plant"]),
                    "All responses adequate length": all(len(resp.get('response', '')) > 50 for resp in [response1.json(), response2.json(), response3.json()])
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"Extended context memory working! Checks: {passed_checks}/5")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Context memory issues: {failed_checks}")
            else:
                failed_responses = [i+1 for i, r in enumerate([response1, response2, response3]) if r.status_code != 200]
                self.log_test(test_name, "FAIL", f"HTTP errors in queries: {failed_responses}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_active_sessions(self):
        """Test Case: Active Sessions"""
        test_name = "Active Sessions"
        
        try:
            response = self.session.get(
                f"{self.base_url}/conversation/sessions/active?limit=5",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                sessions = data.get('sessions', [])
                
                checks = {
                    "Returns sessions array": isinstance(sessions, list),
                    "Has count field": 'count' in data,
                    "Sessions have required fields": all(
                        'session_id' in s and 'message_count' in s and 'updated_at' in s 
                        for s in sessions
                    ) if sessions else True,
                    "Sorted by updated_at": len(sessions) <= 1 or all(
                        sessions[i]['updated_at'] >= sessions[i+1]['updated_at'] 
                        for i in range(len(sessions)-1)
                    ) if sessions else True
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 3:
                    self.log_test(test_name, "PASS", 
                                f"Active sessions endpoint working. Found {len(sessions)} sessions")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Active sessions issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_clear_session(self):
        """Test Case: Clear Session (New Chat)"""
        test_name = "Clear Session (New Chat)"
        
        if not hasattr(self, 'test_session_id'):
            self.log_test(test_name, "FAIL", "No session_id available from previous test")
            return
        
        try:
            # First verify session exists
            check_response = self.session.get(
                f"{self.base_url}/conversation/session/{self.test_session_id}",
                timeout=TIMEOUT
            )
            
            if check_response.status_code != 200:
                self.log_test(test_name, "FAIL", "Session doesn't exist to clear")
                return
            
            # Clear the session
            response = self.session.delete(
                f"{self.base_url}/conversation/session/{self.test_session_id}",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify session is deleted
                verify_response = self.session.get(
                    f"{self.base_url}/conversation/session/{self.test_session_id}",
                    timeout=TIMEOUT
                )
                
                checks = {
                    "Returns confirmation": 'message' in data,
                    "Session ID in response": data.get('session_id') == self.test_session_id,
                    "Session no longer retrievable": verify_response.status_code == 404
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 2:
                    self.log_test(test_name, "PASS", 
                                "Session cleared successfully")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Clear session issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests including Multi-Turn Conversation Support"""
        print("=" * 80)
        print("DIGITAL KRISHI OFFICER - MULTI-TURN CONVERSATION TESTING")
        print("Testing: Session-based multi-turn conversations + Enhanced AI")
        print("=" * 80)
        
        # Test sequence - API connectivity first
        self.test_api_connectivity()
        time.sleep(1)
        
        # Multi-turn conversation tests (HIGH PRIORITY)
        print("\n🔄 MULTI-TURN CONVERSATION TESTS")
        print("-" * 50)
        
        self.test_create_session()
        time.sleep(2)
        
        self.test_multi_turn_conversation()
        time.sleep(2)
        
        self.test_session_history()
        time.sleep(2)
        
        self.test_context_memory_extended()
        time.sleep(2)
        
        self.test_active_sessions()
        time.sleep(2)
        
        self.test_clear_session()
        time.sleep(2)
        
        # Enhanced AI tests (existing functionality)
        print("\n🧠 ENHANCED AI INTELLIGENCE TESTS")
        print("-" * 50)
        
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
        print("TEST SUMMARY - MULTI-TURN CONVERSATION SUPPORT")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['status'] == 'PASS')
        failed = sum(1 for result in self.test_results if result['status'] == 'FAIL')
        total = len(self.test_results)
        
        # Categorize results
        conversation_tests = [r for r in self.test_results if any(keyword in r['test_name'].lower() for keyword in ['session', 'conversation', 'context memory', 'active sessions', 'clear session'])]
        ai_tests = [r for r in self.test_results if r not in conversation_tests]
        
        conv_passed = sum(1 for r in conversation_tests if r['status'] == 'PASS')
        conv_total = len(conversation_tests)
        ai_passed = sum(1 for r in ai_tests if r['status'] == 'PASS')
        ai_total = len(ai_tests)
        
        print(f"📊 OVERALL RESULTS:")
        print(f"   Total Tests: {total}")
        print(f"   Passed: {passed} ✅")
        print(f"   Failed: {failed} ❌")
        print(f"   Success Rate: {(passed/total)*100:.1f}%")
        
        print(f"\n🔄 MULTI-TURN CONVERSATION:")
        print(f"   Tests: {conv_total}")
        print(f"   Passed: {conv_passed} ✅")
        print(f"   Success Rate: {(conv_passed/conv_total)*100:.1f}%" if conv_total > 0 else "   No tests")
        
        print(f"\n🧠 ENHANCED AI:")
        print(f"   Tests: {ai_total}")
        print(f"   Passed: {ai_passed} ✅")
        print(f"   Success Rate: {(ai_passed/ai_total)*100:.1f}%" if ai_total > 0 else "   No tests")
        
        if failed > 0:
            print(f"\n❌ FAILED TESTS ({failed}):")
            for result in self.test_results:
                if result['status'] == 'FAIL':
                    print(f"   ❌ {result['test_name']}: {result['details']}")
        
        # Critical success criteria check
        critical_tests = ['Create Session', 'Multi-Turn Conversation', 'Extended Context Memory (3+ turns)']
        critical_passed = sum(1 for r in self.test_results if r['test_name'] in critical_tests and r['status'] == 'PASS')
        
        print(f"\n🎯 CRITICAL SUCCESS CRITERIA:")
        print(f"   Session creation: {'✅' if any(r['test_name'] == 'Create Session' and r['status'] == 'PASS' for r in self.test_results) else '❌'}")
        print(f"   Multi-turn context: {'✅' if any(r['test_name'] == 'Multi-Turn Conversation' and r['status'] == 'PASS' for r in self.test_results) else '❌'}")
        print(f"   Extended memory: {'✅' if any(r['test_name'] == 'Extended Context Memory (3+ turns)' and r['status'] == 'PASS' for r in self.test_results) else '❌'}")
        
        return passed, failed, total

if __name__ == "__main__":
    tester = KrishiBackendTester()
    passed, failed, total = tester.run_all_tests()
    
    # Exit with appropriate code
    exit(0 if failed == 0 else 1)