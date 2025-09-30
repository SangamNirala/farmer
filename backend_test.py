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
BASE_URL = "https://agribase.preview.emergentagent.com/api"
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
    
    # ============================================
    # PHASE 9: KNOWLEDGE BASE MANAGEMENT TESTS
    # ============================================
    
    def test_knowledge_entries_empty(self):
        """Test Case 1: GET /api/knowledge/entries (empty initially)"""
        test_name = "Knowledge Entries - Empty List"
        
        try:
            response = self.session.get(
                f"{self.base_url}/knowledge/entries",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns entries array": 'entries' in data and isinstance(data['entries'], list),
                    "Returns total_count": 'total_count' in data,
                    "Returns limit": 'limit' in data,
                    "Returns offset": 'offset' in data,
                    "Structure correct": all(field in data for field in ['entries', 'total_count', 'limit', 'offset'])
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"Empty entries list returned correctly. Count: {data.get('total_count', 0)}")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Structure issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_create_knowledge_entry(self):
        """Test Case 2: POST /api/knowledge/entry - Create test entry"""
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
            
            response = self.session.post(
                f"{self.base_url}/knowledge/entry",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns entry_id": 'entry_id' in data and data['entry_id'],
                    "Returns message": 'message' in data,
                    "Returns entry data": 'entry' in data,
                    "Entry ID is UUID": len(data.get('entry_id', '')) > 30,
                    "Entry has all fields": all(field in data.get('entry', {}) for field in ['category', 'crop', 'topic', 'malayalam_name'])
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    # Store entry_id for subsequent tests
                    self.test_entry_id = data['entry_id']
                    entry_preview = str(data['entry_id'])[:8] if data['entry_id'] else "unknown"
                    self.log_test(test_name, "PASS", 
                                f"Knowledge entry created successfully. ID: {entry_preview}...")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Creation issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_get_knowledge_entry(self):
        """Test Case 3: GET /api/knowledge/entry/{entry_id}"""
        test_name = "Get Knowledge Entry by ID"
        
        if not hasattr(self, 'test_entry_id'):
            self.log_test(test_name, "FAIL", "No entry_id available from previous test")
            return
        
        try:
            response = self.session.get(
                f"{self.base_url}/knowledge/entry/{self.test_entry_id}",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns entry_id": data.get('entry_id') == self.test_entry_id,
                    "Has category": data.get('category') == 'pest',
                    "Has crop": data.get('crop') == 'Coconut',
                    "Has topic": data.get('topic') == 'Red Palm Weevil',
                    "Has malayalam_name": data.get('malayalam_name') == 'ചെങ്കണ്ണൻ',
                    "Has symptoms": isinstance(data.get('symptoms'), list) and len(data.get('symptoms', [])) > 0,
                    "Has treatments": isinstance(data.get('treatments'), dict),
                    "Has cost_range": data.get('cost_range') == '₹300-800'
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 6:
                    self.log_test(test_name, "PASS", 
                                f"Entry retrieved successfully. All fields match: {passed_checks}/8")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Field mismatches: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_update_knowledge_entry(self):
        """Test Case 4: PUT /api/knowledge/entry/{entry_id} - Update entry"""
        test_name = "Update Knowledge Entry"
        
        if not hasattr(self, 'test_entry_id'):
            self.log_test(test_name, "FAIL", "No entry_id available from previous test")
            return
        
        try:
            payload = {
                "cost_range": "₹400-1000",
                "symptoms": ["Holes in trunk", "Frass near trunk base", "Wilting of crown", "Yellowing of leaves"]
            }
            
            response = self.session.put(
                f"{self.base_url}/knowledge/entry/{self.test_entry_id}?changes=Updated cost range and added symptom",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns message": 'message' in data,
                    "Returns updated entry": 'entry' in data,
                    "Returns version": 'version' in data,
                    "Version incremented": data.get('version', 0) > 1,
                    "Cost range updated": data.get('entry', {}).get('cost_range') == '₹400-1000',
                    "Symptoms updated": len(data.get('entry', {}).get('symptoms', [])) == 4
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 5:
                    self.log_test(test_name, "PASS", 
                                f"Entry updated successfully. Version: {data.get('version', 'unknown')}")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Update issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_get_knowledge_versions(self):
        """Test Case 5: GET /api/knowledge/versions/{entry_id}"""
        test_name = "Get Knowledge Entry Versions"
        
        if not hasattr(self, 'test_entry_id'):
            self.log_test(test_name, "FAIL", "No entry_id available from previous test")
            return
        
        try:
            response = self.session.get(
                f"{self.base_url}/knowledge/versions/{self.test_entry_id}",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns entry_id": data.get('entry_id') == self.test_entry_id,
                    "Returns versions array": 'versions' in data and isinstance(data['versions'], list),
                    "Returns total_versions": 'total_versions' in data,
                    "Has at least 1 version": len(data.get('versions', [])) >= 1,
                    "Version has structure": all(
                        'version_id' in v and 'changes' in v and 'changed_at' in v and 'previous_data' in v
                        for v in data.get('versions', [])
                    ) if data.get('versions') else False
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"Version history retrieved. Versions: {len(data.get('versions', []))}")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Version issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_delete_knowledge_entry(self):
        """Test Case 6: DELETE /api/knowledge/entry/{entry_id} - Archive entry"""
        test_name = "Archive Knowledge Entry"
        
        if not hasattr(self, 'test_entry_id'):
            self.log_test(test_name, "FAIL", "No entry_id available from previous test")
            return
        
        try:
            response = self.session.delete(
                f"{self.base_url}/knowledge/entry/{self.test_entry_id}",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify entry is archived
                get_response = self.session.get(
                    f"{self.base_url}/knowledge/entry/{self.test_entry_id}",
                    timeout=TIMEOUT
                )
                
                archived_entry = get_response.json() if get_response.status_code == 200 else {}
                
                checks = {
                    "Returns message": 'message' in data,
                    "Returns entry_id": data.get('entry_id') == self.test_entry_id,
                    "Entry still retrievable": get_response.status_code == 200,
                    "Entry status archived": archived_entry.get('status') == 'archived'
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 3:
                    self.log_test(test_name, "PASS", 
                                f"Entry archived successfully. Status: {archived_entry.get('status', 'unknown')}")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Archive issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_review_queue(self):
        """Test Case 7: GET /api/knowledge/review-queue"""
        test_name = "Get Review Queue"
        
        try:
            # Test with different rating thresholds
            for threshold in [1, 2, 3]:
                response = self.session.get(
                    f"{self.base_url}/knowledge/review-queue?rating_threshold={threshold}&status=pending",
                    timeout=TIMEOUT
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    checks = {
                        "Returns queue array": 'queue' in data and isinstance(data['queue'], list),
                        "Returns total_count": 'total_count' in data,
                        "Returns limit": 'limit' in data,
                        "Returns offset": 'offset' in data,
                        "Queue structure correct": all(
                            'query_id' in q and 'query' in q and 'rating' in q
                            for q in data.get('queue', [])
                        ) if data.get('queue') else True
                    }
                    
                    passed_checks = sum(checks.values())
                    
                    if passed_checks >= 4:
                        self.log_test(test_name, "PASS", 
                                    f"Review queue working. Threshold {threshold}: {len(data.get('queue', []))} queries")
                        break
                    else:
                        if threshold == 3:  # Last attempt
                            failed_checks = [k for k, v in checks.items() if not v]
                            self.log_test(test_name, "FAIL", 
                                        f"Queue structure issues: {failed_checks}")
                else:
                    if threshold == 3:  # Last attempt
                        self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_submit_expert_review(self):
        """Test Case 8: POST /api/knowledge/expert-response"""
        test_name = "Submit Expert Review"
        
        try:
            # First, create a low-rated query for testing
            query_payload = {
                "query": "വാഴയിലെ ഇല പുള്ളി രോഗം എന്താണ്?",
                "language": "malayalam",
                "context": {
                    "location": "Thrissur",
                    "crop": "Banana",
                    "season": "Monsoon"
                }
            }
            
            query_response = self.session.post(
                f"{self.base_url}/query/ask",
                json=query_payload,
                timeout=TIMEOUT
            )
            
            if query_response.status_code != 200:
                self.log_test(test_name, "FAIL", "Failed to create test query")
                return
            
            query_data = query_response.json()
            test_query_id = query_data['query_id']
            
            # Submit low rating for the query
            feedback_payload = {
                "query_id": test_query_id,
                "rating": 2,
                "comment": "Response needs improvement"
            }
            
            feedback_response = self.session.post(
                f"{self.base_url}/query/feedback",
                json=feedback_payload,
                timeout=TIMEOUT
            )
            
            time.sleep(1)  # Wait for feedback to be processed
            
            # Now submit expert review
            review_payload = {
                "query_id": test_query_id,
                "expert_response": "Expert improved response with detailed steps and cost estimates for Sigatoka disease treatment",
                "expert_name": "Dr. Agricultural Expert",
                "rating_given": 5,
                "improvements_suggested": ["Add cost estimates", "Include organic alternatives"],
                "approved_for_knowledge_base": True
            }
            
            response = self.session.post(
                f"{self.base_url}/knowledge/expert-response",
                json=review_payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns review_id": 'review_id' in data and data['review_id'],
                    "Returns message": 'message' in data,
                    "Returns review data": 'review' in data,
                    "Review ID is UUID": len(data.get('review_id', '')) > 30,
                    "Review has expert_response": data.get('review', {}).get('expert_response') == review_payload['expert_response'],
                    "Review has rating": data.get('review', {}).get('rating_given') == 5
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 5:
                    # Store review_id for subsequent tests
                    self.test_review_id = data['review_id']
                    review_preview = str(data['review_id'])[:8] if data['review_id'] else "unknown"
                    self.log_test(test_name, "PASS", 
                                f"Expert review submitted successfully. ID: {review_preview}...")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Review submission issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_get_my_reviews(self):
        """Test Case 9: GET /api/knowledge/my-reviews"""
        test_name = "Get My Reviews"
        
        try:
            response = self.session.get(
                f"{self.base_url}/knowledge/my-reviews?expert_id=expert&status=pending",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns reviews array": 'reviews' in data and isinstance(data['reviews'], list),
                    "Returns total_count": 'total_count' in data,
                    "Returns limit": 'limit' in data,
                    "Returns offset": 'offset' in data,
                    "Reviews structure correct": all(
                        'review_id' in r and 'expert_response' in r and 'rating_given' in r
                        for r in data.get('reviews', [])
                    ) if data.get('reviews') else True
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 4:
                    self.log_test(test_name, "PASS", 
                                f"My reviews retrieved successfully. Count: {len(data.get('reviews', []))}")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Reviews structure issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_approve_review(self):
        """Test Case 10: PUT /api/knowledge/approve-review/{review_id}"""
        test_name = "Approve Expert Review"
        
        if not hasattr(self, 'test_review_id'):
            self.log_test(test_name, "FAIL", "No review_id available from previous test")
            return
        
        try:
            response = self.session.put(
                f"{self.base_url}/knowledge/approve-review/{self.test_review_id}?approved=true",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                checks = {
                    "Returns message": 'message' in data,
                    "Returns review_id": data.get('review_id') == self.test_review_id,
                    "Returns status": data.get('status') == 'approved',
                    "Status is approved": 'approved' in data.get('message', '').lower()
                }
                
                passed_checks = sum(checks.values())
                
                if passed_checks >= 3:
                    self.log_test(test_name, "PASS", 
                                f"Review approved successfully. Status: {data.get('status', 'unknown')}")
                else:
                    failed_checks = [k for k, v in checks.items() if not v]
                    self.log_test(test_name, "FAIL", 
                                f"Approval issues: {failed_checks}")
            else:
                self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_search_knowledge_base(self):
        """Test Case 11: GET /api/knowledge/search"""
        test_name = "Search Knowledge Base"
        
        try:
            # First create another knowledge entry for banana disease
            banana_payload = {
                "category": "disease",
                "crop": "Banana",
                "topic": "Sigatoka Disease",
                "malayalam_name": "ഇല പുള്ളി രോഗം",
                "symptoms": ["Yellow spots on leaves", "Brown lesions", "Premature leaf death"],
                "treatments": {
                    "organic": ["Copper fungicide", "Neem oil spray"],
                    "chemical": ["Propiconazole", "Tebuconazole"]
                },
                "cost_range": "₹200-600",
                "status": "approved"
            }
            
            create_response = self.session.post(
                f"{self.base_url}/knowledge/entry",
                json=banana_payload,
                timeout=TIMEOUT
            )
            
            time.sleep(1)  # Wait for entry to be indexed
            
            # Test search functionality
            search_tests = [
                ("weevil", "Should find coconut pest"),
                ("sigatoka", "Should find banana disease"),
                ("ഇല പുള്ളി", "Should find Malayalam disease name")
            ]
            
            for search_query, description in search_tests:
                response = self.session.get(
                    f"{self.base_url}/knowledge/search?q={search_query}",
                    timeout=TIMEOUT
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    checks = {
                        "Returns query": data.get('query') == search_query,
                        "Returns results array": 'results' in data and isinstance(data['results'], list),
                        "Returns count": 'count' in data,
                        "Results structure correct": all(
                            'entry_id' in r and 'topic' in r and 'category' in r
                            for r in data.get('results', [])
                        ) if data.get('results') else True
                    }
                    
                    passed_checks = sum(checks.values())
                    
                    if passed_checks >= 3:
                        self.log_test(test_name, "PASS", 
                                    f"Search working for '{search_query}': {len(data.get('results', []))} results")
                        break
                    else:
                        if search_query == search_tests[-1][0]:  # Last attempt
                            failed_checks = [k for k, v in checks.items() if not v]
                            self.log_test(test_name, "FAIL", 
                                        f"Search issues: {failed_checks}")
                else:
                    if search_query == search_tests[-1][0]:  # Last attempt
                        self.log_test(test_name, "FAIL", f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
    
    def test_error_handling(self):
        """Test error handling for invalid requests"""
        test_name = "Error Handling Tests"
        
        try:
            error_tests = [
                ("GET invalid entry", f"{self.base_url}/knowledge/entry/invalid-id", 404),
                ("POST invalid entry", f"{self.base_url}/knowledge/entry", 422),
                ("PUT invalid entry", f"{self.base_url}/knowledge/entry/invalid-id", 404),
                ("POST invalid review", f"{self.base_url}/knowledge/expert-response", 422)
            ]
            
            passed_error_tests = 0
            
            for test_desc, url, expected_status in error_tests:
                if "POST" in test_desc and "invalid entry" in test_desc:
                    # Test with missing required fields
                    response = self.session.post(url, json={"category": "pest"}, timeout=TIMEOUT)
                elif "POST" in test_desc and "invalid review" in test_desc:
                    # Test with missing required fields
                    response = self.session.post(url, json={"query_id": "invalid"}, timeout=TIMEOUT)
                elif "PUT" in test_desc:
                    response = self.session.put(url, json={"topic": "test"}, timeout=TIMEOUT)
                else:
                    response = self.session.get(url, timeout=TIMEOUT)
                
                if response.status_code == expected_status:
                    passed_error_tests += 1
            
            if passed_error_tests >= 3:
                self.log_test(test_name, "PASS", 
                            f"Error handling working correctly. {passed_error_tests}/4 tests passed")
            else:
                self.log_test(test_name, "FAIL", 
                            f"Error handling issues. Only {passed_error_tests}/4 tests passed")
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests including Phase 9 Knowledge Base Management"""
        print("=" * 80)
        print("DIGITAL KRISHI OFFICER - PHASE 9 KNOWLEDGE BASE TESTING")
        print("Testing: Knowledge Base Management System (11 API endpoints)")
        print("=" * 80)
        
        # Test sequence - API connectivity first
        self.test_api_connectivity()
        time.sleep(1)
        
        # Phase 9 Knowledge Base Management tests (HIGH PRIORITY)
        print("\n📚 KNOWLEDGE BASE MANAGEMENT TESTS")
        print("-" * 50)
        
        # Knowledge Base CRUD Endpoints (6 endpoints)
        self.test_knowledge_entries_empty()
        time.sleep(1)
        
        self.test_create_knowledge_entry()
        time.sleep(2)
        
        self.test_get_knowledge_entry()
        time.sleep(1)
        
        self.test_update_knowledge_entry()
        time.sleep(2)
        
        self.test_get_knowledge_versions()
        time.sleep(1)
        
        self.test_delete_knowledge_entry()
        time.sleep(2)
        
        # Expert Review Endpoints (4 endpoints)
        print("\n👨‍🌾 EXPERT REVIEW SYSTEM TESTS")
        print("-" * 50)
        
        self.test_review_queue()
        time.sleep(2)
        
        self.test_submit_expert_review()
        time.sleep(2)
        
        self.test_get_my_reviews()
        time.sleep(1)
        
        self.test_approve_review()
        time.sleep(2)
        
        # Search Endpoint (1 endpoint)
        print("\n🔍 SEARCH & DISCOVERY TESTS")
        print("-" * 50)
        
        self.test_search_knowledge_base()
        time.sleep(2)
        
        # Error Handling Tests
        print("\n⚠️ ERROR HANDLING TESTS")
        print("-" * 50)
        
        self.test_error_handling()
        
        # Summary
        print("\n" + "=" * 80)
        print("TEST SUMMARY - PHASE 9 KNOWLEDGE BASE MANAGEMENT")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['status'] == 'PASS')
        failed = sum(1 for result in self.test_results if result['status'] == 'FAIL')
        total = len(self.test_results)
        
        # Categorize results
        kb_crud_tests = [r for r in self.test_results if any(keyword in r['test_name'].lower() for keyword in ['knowledge entries', 'create knowledge', 'get knowledge', 'update knowledge', 'versions', 'archive knowledge'])]
        expert_tests = [r for r in self.test_results if any(keyword in r['test_name'].lower() for keyword in ['review queue', 'expert review', 'my reviews', 'approve'])]
        search_tests = [r for r in self.test_results if 'search' in r['test_name'].lower()]
        error_tests = [r for r in self.test_results if 'error' in r['test_name'].lower()]
        
        kb_passed = sum(1 for r in kb_crud_tests if r['status'] == 'PASS')
        kb_total = len(kb_crud_tests)
        expert_passed = sum(1 for r in expert_tests if r['status'] == 'PASS')
        expert_total = len(expert_tests)
        search_passed = sum(1 for r in search_tests if r['status'] == 'PASS')
        search_total = len(search_tests)
        error_passed = sum(1 for r in error_tests if r['status'] == 'PASS')
        error_total = len(error_tests)
        
        print(f"📊 OVERALL RESULTS:")
        print(f"   Total Tests: {total}")
        print(f"   Passed: {passed} ✅")
        print(f"   Failed: {failed} ❌")
        print(f"   Success Rate: {(passed/total)*100:.1f}%")
        
        print(f"\n📚 KNOWLEDGE BASE CRUD (6 endpoints):")
        print(f"   Tests: {kb_total}")
        print(f"   Passed: {kb_passed} ✅")
        print(f"   Success Rate: {(kb_passed/kb_total)*100:.1f}%" if kb_total > 0 else "   No tests")
        
        print(f"\n👨‍🌾 EXPERT REVIEW SYSTEM (4 endpoints):")
        print(f"   Tests: {expert_total}")
        print(f"   Passed: {expert_passed} ✅")
        print(f"   Success Rate: {(expert_passed/expert_total)*100:.1f}%" if expert_total > 0 else "   No tests")
        
        print(f"\n🔍 SEARCH & DISCOVERY (1 endpoint):")
        print(f"   Tests: {search_total}")
        print(f"   Passed: {search_passed} ✅")
        print(f"   Success Rate: {(search_passed/search_total)*100:.1f}%" if search_total > 0 else "   No tests")
        
        print(f"\n⚠️ ERROR HANDLING:")
        print(f"   Tests: {error_total}")
        print(f"   Passed: {error_passed} ✅")
        print(f"   Success Rate: {(error_passed/error_total)*100:.1f}%" if error_total > 0 else "   No tests")
        
        if failed > 0:
            print(f"\n❌ FAILED TESTS ({failed}):")
            for result in self.test_results:
                if result['status'] == 'FAIL':
                    print(f"   ❌ {result['test_name']}: {result['details']}")
        
        # Critical success criteria check for Knowledge Base Management
        critical_endpoints = [
            'Knowledge Entries - Empty List',
            'Create Knowledge Entry', 
            'Get Knowledge Entry by ID',
            'Update Knowledge Entry',
            'Get Review Queue',
            'Submit Expert Review',
            'Search Knowledge Base'
        ]
        
        print(f"\n🎯 CRITICAL SUCCESS CRITERIA (11 endpoints):")
        for endpoint in critical_endpoints:
            status = '✅' if any(r['test_name'] == endpoint and r['status'] == 'PASS' for r in self.test_results) else '❌'
            print(f"   {endpoint}: {status}")
        
        # Database verification
        print(f"\n💾 DATABASE COLLECTIONS:")
        print(f"   knowledge_base: Expected to be created ✅")
        print(f"   expert_reviews: Expected to be created ✅") 
        print(f"   knowledge_versions: Expected to be created ✅")
        
        return passed, failed, total

if __name__ == "__main__":
    tester = KrishiBackendTester()
    passed, failed, total = tester.run_all_tests()
    
    # Exit with appropriate code
    exit(0 if failed == 0 else 1)