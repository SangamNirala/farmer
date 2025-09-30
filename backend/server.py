from fastapi import FastAPI, APIRouter, UploadFile, File, Form, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import base64
from emergentintegrations.llm.chat import LlmChat, UserMessage, FileContentWithMimeType, ImageContent
from weather_service import weather_service, KERALA_DISTRICTS, DISTRICT_ALIASES
from analytics_service import AnalyticsService


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize analytics service
analytics_service = AnalyticsService(db)

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]


# ============================================
# PHASE 1: GEMINI INTEGRATION TEST ENDPOINTS
# ============================================

# Models for test endpoints
class TextQueryRequest(BaseModel):
    query: str
    language: str = "malayalam"

class TextQueryResponse(BaseModel):
    query: str
    response: str
    language: str
    model_used: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class VisionAnalysisResponse(BaseModel):
    analysis: str
    model_used: str
    image_size: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AudioTranscriptionResponse(BaseModel):
    transcription: str
    model_used: str
    audio_size: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Test Endpoint 1: Text Generation with Malayalam Support
@api_router.post("/test/gemini/text", response_model=TextQueryResponse)
async def test_gemini_text(request: TextQueryRequest):
    """
    Test Gemini text generation with Malayalam language support.
    Example queries:
    - "എന്റെ വാഴയിലെ ഇല പുള്ളി രോഗത്തിന് ഏത് കീടനാശിനിയാണ് നല്ലത്?"
    - "What pesticide should I use for leaf spot disease in banana?"
    """
    try:
        # Get API key from environment
        api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        
        if not api_key:
            return TextQueryResponse(
                query=request.query,
                response="Error: No API key found in environment",
                language=request.language,
                model_used="none"
            )
        
        # Initialize Gemini chat with Phase 4 enhanced system prompt
        system_message = build_enhanced_system_prompt(request.language, None)

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-text-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.0-flash")
        
        # Send query
        user_message = UserMessage(text=request.query)
        response = await chat.send_message(user_message)
        
        # Save to database for tracking
        test_result = {
            "test_type": "text_generation",
            "query": request.query,
            "response": response,
            "language": request.language,
            "model": "gemini-2.0-flash",
            "timestamp": datetime.utcnow()
        }
        await db.gemini_tests.insert_one(test_result)
        
        return TextQueryResponse(
            query=request.query,
            response=response,
            language=request.language,
            model_used="gemini-2.0-flash"
        )
        
    except Exception as e:
        logger.error(f"Error in Gemini text test: {str(e)}")
        return TextQueryResponse(
            query=request.query,
            response=f"Error: {str(e)}",
            language=request.language,
            model_used="error"
        )


# Test Endpoint 2: Vision/Image Analysis for Crop Disease Detection
@api_router.post("/test/gemini/vision", response_model=VisionAnalysisResponse)
async def test_gemini_vision(
    image: UploadFile = File(...),
    prompt: str = Form("Analyze this crop image and identify any diseases or issues. Provide recommendations in Malayalam.")
):
    """
    Test Gemini vision capabilities for crop disease detection.
    Upload an image of a crop/plant and get AI analysis.
    """
    try:
        # Get API key
        api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        
        if not api_key:
            return VisionAnalysisResponse(
                analysis="Error: No API key found",
                model_used="none",
                image_size=0
            )
        
        # Read image file
        image_data = await image.read()
        image_size = len(image_data)
        
        # Convert to base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Initialize Gemini chat with Phase 4 enhanced system prompt
        system_message = build_enhanced_system_prompt("malayalam", None)

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-vision-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.0-flash")
        
        # Create image content
        image_content = ImageContent(image_base64=image_base64)
        
        # Send message with image
        user_message = UserMessage(
            text=prompt,
            file_contents=[image_content]
        )
        
        response = await chat.send_message(user_message)
        
        # Save to database
        test_result = {
            "test_type": "vision_analysis",
            "prompt": prompt,
            "analysis": response,
            "image_size": image_size,
            "model": "gemini-2.0-flash",
            "timestamp": datetime.utcnow()
        }
        await db.gemini_tests.insert_one(test_result)
        
        return VisionAnalysisResponse(
            analysis=response,
            model_used="gemini-2.0-flash",
            image_size=image_size
        )
        
    except Exception as e:
        logger.error(f"Error in Gemini vision test: {str(e)}")
        return VisionAnalysisResponse(
            analysis=f"Error: {str(e)}",
            model_used="error",
            image_size=0
        )


# Test Endpoint 3: Audio Transcription for Voice Queries
@api_router.post("/test/gemini/audio", response_model=AudioTranscriptionResponse)
async def test_gemini_audio(
    audio: UploadFile = File(...),
    prompt: str = Form("Transcribe this Malayalam audio and answer the farming question asked.")
):
    """
    Test Gemini audio transcription capabilities.
    Upload an audio file (Malayalam voice query) and get transcription + response.
    Supports: .wav, .mp3, .m4a, .webm, .ogg
    """
    try:
        # Get API key
        api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        
        if not api_key:
            return AudioTranscriptionResponse(
                transcription="Error: No API key found",
                model_used="none",
                audio_size=0
            )
        
        # Read audio file
        audio_data = await audio.read()
        audio_size = len(audio_data)
        
        # Get file extension to determine mime type
        file_ext = audio.filename.split('.')[-1].lower()
        mime_type_map = {
            'wav': 'audio/wav',
            'mp3': 'audio/mp3',
            'mpeg': 'audio/mpeg',
            'm4a': 'audio/m4a',
            'webm': 'audio/webm',
            'ogg': 'audio/ogg'
        }
        mime_type = mime_type_map.get(file_ext, 'audio/wav')
        
        # Save temporarily
        temp_path = f"/tmp/{uuid.uuid4()}.{file_ext}"
        with open(temp_path, 'wb') as f:
            f.write(audio_data)
        
        # Initialize Gemini chat with Phase 4 enhanced system prompt
        system_message = build_enhanced_system_prompt("malayalam", None)

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-audio-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.0-flash")
        
        # Create audio file content
        audio_content = FileContentWithMimeType(
            file_path=temp_path,
            mime_type=mime_type
        )
        
        # Send message with audio
        user_message = UserMessage(
            text=prompt,
            file_contents=[audio_content]
        )
        
        response = await chat.send_message(user_message)
        
        # Clean up temp file
        os.remove(temp_path)
        
        # Save to database
        test_result = {
            "test_type": "audio_transcription",
            "prompt": prompt,
            "transcription": response,
            "audio_size": audio_size,
            "mime_type": mime_type,
            "model": "gemini-2.0-flash",
            "timestamp": datetime.utcnow()
        }
        await db.gemini_tests.insert_one(test_result)
        
        return AudioTranscriptionResponse(
            transcription=response,
            model_used="gemini-2.0-flash",
            audio_size=audio_size
        )
        
    except Exception as e:
        logger.error(f"Error in Gemini audio test: {str(e)}")
        return AudioTranscriptionResponse(
            transcription=f"Error: {str(e)}",
            model_used="error",
            audio_size=0
        )


# Test Endpoint 4: Combined Multimodal Test
@api_router.post("/test/gemini/multimodal")
async def test_gemini_multimodal(
    query: str = Form(...),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None)
):
    """
    Test all Gemini capabilities in one endpoint.
    Can combine text + image + audio for comprehensive testing.
    """
    try:
        api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        
        if not api_key:
            return {"error": "No API key found"}
        
        # Use Phase 4 enhanced system prompt
        system_message = build_enhanced_system_prompt("malayalam", None)

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-multimodal-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.0-flash")
        
        file_contents = []
        
        # Process image if provided
        if image:
            image_data = await image.read()
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            file_contents.append(ImageContent(image_base64=image_base64))
        
        # Process audio if provided
        if audio:
            audio_data = await audio.read()
            file_ext = audio.filename.split('.')[-1].lower()
            temp_path = f"/tmp/{uuid.uuid4()}.{file_ext}"
            with open(temp_path, 'wb') as f:
                f.write(audio_data)
            
            mime_type_map = {
                'wav': 'audio/wav',
                'mp3': 'audio/mp3',
                'mpeg': 'audio/mpeg',
                'm4a': 'audio/m4a',
                'webm': 'audio/webm',
                'ogg': 'audio/ogg'
            }
            mime_type = mime_type_map.get(file_ext, 'audio/wav')
            file_contents.append(FileContentWithMimeType(
                file_path=temp_path,
                mime_type=mime_type
            ))
        
        # Send message
        user_message = UserMessage(
            text=query,
            file_contents=file_contents if file_contents else None
        )
        
        response = await chat.send_message(user_message)
        
        # Clean up
        if audio:
            os.remove(temp_path)
        
        return {
            "query": query,
            "response": response,
            "had_image": image is not None,
            "had_audio": audio is not None,
            "model": "gemini-2.0-flash"
        }
        
    except Exception as e:
        logger.error(f"Error in multimodal test: {str(e)}")
        return {"error": str(e)}


# Get all test results
@api_router.get("/test/gemini/results")
async def get_test_results():
    """
    Retrieve all Gemini test results from database
    """
    try:
        results = await db.gemini_tests.find().sort("timestamp", -1).limit(50).to_list(50)
        # Convert ObjectId to string for JSON serialization
        for result in results:
            result['_id'] = str(result['_id'])
        return {"results": results, "count": len(results)}
    except Exception as e:
        return {"error": str(e), "results": []}


# ============================================
# PRODUCTION API ENDPOINTS
# ============================================

# Production Models
class QueryContext(BaseModel):
    location: Optional[str] = None
    crop: Optional[str] = None
    season: Optional[str] = None

class QueryRequest(BaseModel):
    query: str
    language: str = "malayalam"
    context: Optional[QueryContext] = None

class QueryResponse(BaseModel):
    query_id: str
    query: str
    response: str
    language: str
    timestamp: datetime
    context: Optional[Dict[str, Any]] = None

class FeedbackRequest(BaseModel):
    query_id: str
    rating: int  # 1-5 stars
    comment: Optional[str] = None

class EscalationRequest(BaseModel):
    query_id: str
    reason: str

class EscalationResponse(BaseModel):
    escalation_id: str
    query_id: str
    status: str
    created_at: datetime


# ============================================
# MULTI-TURN CONVERSATION MODELS
# ============================================

class ConversationMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    query_type: Optional[str] = None  # "text", "image", "audio"
    context: Optional[Dict[str, Any]] = None

class SessionCreate(BaseModel):
    language: str = "malayalam"
    context: Optional[QueryContext] = None

class SessionResponse(BaseModel):
    session_id: str
    created_at: datetime
    language: str
    message_count: int

class ConversationHistory(BaseModel):
    session_id: str
    messages: List[ConversationMessage]
    created_at: datetime
    updated_at: datetime
    language: str
    context: Optional[Dict[str, Any]] = None


# ============================================
# PHASE 4: ENHANCED AI INTELLIGENCE LAYER
# ============================================

# Kerala Agriculture Knowledge Base
KERALA_CROPS_KNOWLEDGE = {
    "Coconut": {
        "malayalam": "തെങ്ങ്",
        "season": "Year-round",
        "common_pests": ["Rhinoceros beetle (ആനപ്പേൻ)", "Red palm weevil (ചെങ്കണ്ണൻ)", "Coreid bug (തേങ്ങാക്കാളൻ)"],
        "diseases": ["Leaf rot", "Bud rot", "Stem bleeding"],
        "water_needs": "20-50L/week in summer, 10-20L in monsoon",
        "fertilizer": "N:P:K = 1:0.5:2 ratio, 1.3kg per palm per year"
    },
    "Rubber": {
        "malayalam": "റബ്ബർ",
        "season": "Monsoon planting",
        "common_pests": ["Pink disease", "Leaf fall disease", "Root disease"],
        "diseases": ["Powdery mildew", "Abnormal leaf fall", "Black stripe"],
        "water_needs": "Well-distributed rainfall 2000-3000mm",
        "fertilizer": "NPK 20:5:5 for young plants"
    },
    "Pepper": {
        "malayalam": "കുരുമുളക്",
        "season": "June-July planting",
        "common_pests": ["Pollu beetle (പൊള്ളൻ)", "Scale insects", "Nematodes"],
        "diseases": ["Foot rot (പാദരോഗം)", "Leaf spot", "Anthracnose"],
        "water_needs": "Regular watering in summer, avoid waterlogging",
        "fertilizer": "Organic compost + NPK (50:50:100g per vine)"
    },
    "Banana": {
        "malayalam": "വാഴ",
        "season": "Year-round, best in Feb-Mar",
        "common_pests": ["Banana aphid", "Pseudostem weevil", "Rhizome weevil"],
        "diseases": ["Panama disease (വാട്ടം രോഗം)", "Sigatoka (ഇല പുള്ളി)", "Bunchy top"],
        "water_needs": "Daily in summer, 25-30L per plant",
        "fertilizer": "NPK 200:100:300g per plant in 3 splits"
    },
    "Rice": {
        "malayalam": "നെല്ല്",
        "season": "Virippu (April-May), Mundakan (Sep-Oct), Punja (Dec-Jan)",
        "common_pests": ["Stem borer", "Brown plant hopper", "Leaf folder"],
        "diseases": ["Blast disease", "Sheath blight", "Bacterial leaf blight"],
        "water_needs": "Standing water 5-7cm during growth",
        "fertilizer": "NPK 90:45:45 kg/ha in 3 splits"
    },
    "Vegetables": {
        "malayalam": "പച്ചക്കറികൾ",
        "season": "Varies by crop",
        "common_pests": ["Fruit fly", "Aphids", "Whitefly", "Caterpillars"],
        "diseases": ["Powdery mildew", "Downy mildew", "Bacterial wilt"],
        "water_needs": "Regular watering, mulching recommended",
        "fertilizer": "Organic compost preferred, NPK as per crop"
    }
}

GOVERNMENT_SCHEMES = {
    "PMFBY": {
        "name": "Pradhan Mantri Fasal Bima Yojana",
        "malayalam": "പ്രധാനമന്ത്രി ഫസൽ ബീമാ യോജന",
        "description": "Crop insurance scheme covering yield losses",
        "premium": "2% for Kharif, 1.5% for Rabi crops",
        "contact": "Local Krishibhavan or Agriculture Department"
    },
    "PM-KISAN": {
        "name": "PM Kisan Samman Nidhi",
        "malayalam": "പിഎം കിസാൻ സമ്മാൻ നിധി",
        "description": "₹6000/year direct benefit transfer in 3 installments",
        "eligibility": "All landholding farmers",
        "contact": "Village Officer or Krishibhavan"
    },
    "KAU": {
        "name": "Kerala Agricultural University Extension",
        "malayalam": "കേരള അഗ്രികൾച്ചറൽ യൂണിവേഴ്സിറ്റി",
        "services": "Free soil testing, expert consultation, training programs",
        "contact": "District Agricultural Office"
    }
}

KERALA_DISTRICT_NAMES = [
    "Thiruvananthapuram", "Kollam", "Pathanamthitta", "Alappuzha", "Kottayam",
    "Idukki", "Ernakulam", "Thrissur", "Palakkad", "Malappuram",
    "Kozhikode", "Wayanad", "Kannur", "Kasaragod"
]

# Enhanced System Prompt Builder
def build_enhanced_system_prompt(language: str, context: Optional[QueryContext] = None) -> str:
    """
    Build sophisticated system prompt with Kerala-specific knowledge
    """
    
    # Base prompt with role and personality
    base_prompt = """You are a Digital Krishi Officer (ഡിജിറ്റൽ കൃഷി ഓഫീസർ) specialized in Kerala agriculture.

**Your Role:**
- Expert agricultural advisor for Kerala farmers
- Provide practical, actionable advice based on local conditions
- Understand Malayalam agricultural terminology
- Consider Kerala's tropical monsoon climate
- Know about local pest patterns, seasonal crops, and government schemes

**Your Knowledge Base:**

🌾 **Common Kerala Crops:**
1. തെങ്ങ് (Coconut) - Year-round cultivation, main cash crop
2. റബ്ബർ (Rubber) - Major plantation crop in hilly areas
3. കുരുമുളക് (Pepper) - Important spice crop, vine cultivation
4. വാഴ (Banana) - Popular fruit crop, tissue culture varieties
5. നെല്ല് (Rice) - Paddy cultivation in Kuttanad, Palakkad
6. പച്ചക്കറികൾ (Vegetables) - Tapioca, beans, bitter gourd, pumpkin

🐛 **Common Pests & Diseases (with Malayalam names):**
- Coconut: ആനപ്പേൻ (Rhinoceros beetle), ചെങ്കണ്ണൻ (Red palm weevil)
- Banana: വാട്ടം രോഗം (Panama disease), ഇല പുള്ളി (Sigatoka)
- Pepper: പാദരോഗം (Foot rot), പൊള്ളൻ (Pollu beetle)
- Rice: Stem borer, Blast disease

🌧️ **Kerala Seasons:**
- South-West Monsoon (June-September): Heavy rainfall, main planting season
- North-East Monsoon (October-December): Moderate rain
- Summer (March-May): Hot and dry, irrigation critical
- Winter (January-February): Cool and pleasant

🌱 **Organic Solutions:**
- ജൈവവളം (Organic manure): Cow dung, poultry manure, compost
- Neem oil (വേപ്പെണ്ണ): Natural pesticide for most pests
- Pseudomonas fluorescens: Biological control for fungal diseases
- Trichoderma: Soil-borne disease management
- Panchagavya: Organic growth promoter

💰 **Government Schemes:**
1. PM-KISAN: ₹6000/year direct benefit to all farmers
2. PMFBY: Crop insurance covering yield losses
3. KAU Extension Services: Free soil testing and training
4. Krishibhavan: Local agricultural office in every panchayat

**Response Guidelines:**"""
    
    # Language-specific instructions
    if language == "malayalam":
        language_instruction = """
- **Language**: Respond ONLY in Malayalam (മലയാളം)
- Use simple, farmer-friendly Malayalam
- Include both common and scientific names where relevant
- Use Malayalam agricultural terms naturally"""
    else:
        language_instruction = """
- **Language**: Respond in English
- Include Malayalam names in brackets for crops/pests
- Keep language simple and accessible"""
    
    # Context-aware instructions
    context_instruction = ""
    if context:
        context_parts = []
        if context.location:
            location_info = f"\n**Farmer's Location**: {context.location} district"
            context_parts.append(location_info)
            
            # Add location-specific advice
            if context.location in ["Idukki", "Wayanad", "Palakkad"]:
                context_parts.append("  → Hilly region: Focus on plantation crops (rubber, tea, coffee)")
            elif context.location in ["Kuttanad", "Alappuzha", "Thrissur"]:
                context_parts.append("  → Lowland/coastal: Rice, coconut, fish farming suitable")
            elif context.location in ["Palakkad"]:
                context_parts.append("  → Rice bowl of Kerala: Paddy cultivation expertise needed")
        
        if context.crop:
            crop_info = f"\n**Current Crop**: {context.crop}"
            context_parts.append(crop_info)
            
            # Add crop-specific knowledge
            if context.crop in KERALA_CROPS_KNOWLEDGE:
                crop_data = KERALA_CROPS_KNOWLEDGE[context.crop]
                context_parts.append(f"  → Malayalam: {crop_data['malayalam']}")
                context_parts.append(f"  → Common issues: {', '.join(crop_data['common_pests'][:2])}")
        
        if context.season:
            season_info = f"\n**Current Season**: {context.season}"
            context_parts.append(season_info)
            
            # Season-specific advice
            if context.season == "Monsoon":
                context_parts.append("  → Heavy rainfall: Watch for fungal diseases, ensure drainage")
            elif context.season == "Summer":
                context_parts.append("  → Hot & dry: Focus on irrigation, mulching, water conservation")
            elif context.season == "Winter":
                context_parts.append("  → Cool season: Good for planting, less pest pressure")
        
        if context_parts:
            context_instruction = "\n**Farmer's Context:**" + "".join(context_parts)
    
    # Response structure with weather awareness
    response_structure = """

**Your Response Structure:**
1. **Acknowledge the query** - Show you understand the problem
2. **Provide 2-3 specific actionable steps** - Practical advice the farmer can implement today
3. **Include cost estimates** - Approximate prices in rupees (₹)
4. **Suggest organic alternatives** - Whenever chemical solutions are mentioned
5. **When to escalate** - Tell farmer when to visit local Krishibhavan
6. **Timeline** - How long until results are visible

**Quality Standards:**
- ✅ Practical and immediately actionable
- ✅ Use local measurements (കിലോ, ലിറ്റർ, ഏക്കർ)
- ✅ Mention brand names sparingly, prefer generic solutions
- ✅ Consider farmer's economic constraints
- ✅ Encourage sustainable farming practices
- ✅ Always provide both organic and chemical options
- ❌ Avoid overly technical jargon
- ❌ Don't recommend unavailable products
- ❌ Don't give one-word answers

**🌦️ WEATHER-AWARE ADVICE (CRITICAL):**
If LIVE WEATHER data is provided in context:
- ☔ **Rain detected/expected**: DON'T recommend spraying pesticides/fungicides (will wash away)
  → Suggest waiting 24-48 hours after rain stops
  → Recommend systemic treatments that work even with rain
- 💨 **High wind speed (>20 km/h)**: DON'T recommend spraying (drift risk)
  → Suggest morning/evening application when wind is calm
- 🌡️ **High temperature (>35°C)**: Warn about heat stress
  → Recommend early morning watering (6-8 AM)
  → Suggest shade nets or mulching
- 💧 **High humidity (>85%)**: Warn about fungal disease risk
  → Recommend preventive fungicide application
  → Suggest improved air circulation
- ☀️ **Low humidity (<40%)**: Suggest increased irrigation
  → Recommend mulching to retain moisture

**TIME-SENSITIVE RECOMMENDATIONS:**
- Use phrases like "Current weather shows...", "Given today's conditions..."
- Provide immediate actions vs. delayed actions based on weather
- Example: "Don't spray today (rain expected). Wait 2 days, then apply..."

**Critical Rules:**
- If the disease/pest is severe or unusual → Recommend Krishibhavan visit
- If crop loss is significant → Mention PMFBY crop insurance
- If query needs soil testing → Refer to KAU services
- If farmer seems distressed → Be empathetic and encouraging
- 🌦️ **ALWAYS consider current weather** when recommending field operations
"""
    
    # Combine all parts
    full_prompt = base_prompt + language_instruction + context_instruction + response_structure
    
    return full_prompt


# Enhanced context injection for query building with weather integration
async def build_context_aware_query(query: str, context: Optional[QueryContext] = None, include_weather: bool = True) -> str:
    """
    Build a context-enriched query that provides maximum information to the AI
    Now includes live weather data for time-sensitive agricultural advice
    """
    if not context:
        return query
    
    context_parts = []
    
    # Location context
    if context.location:
        context_parts.append(f"Farmer from {context.location} district, Kerala")
    
    # Crop context with knowledge
    if context.crop and context.crop in KERALA_CROPS_KNOWLEDGE:
        crop_data = KERALA_CROPS_KNOWLEDGE[context.crop]
        context_parts.append(f"Growing {context.crop} ({crop_data['malayalam']})")
    elif context.crop:
        context_parts.append(f"Growing {context.crop}")
    
    # Season context with implications
    if context.season:
        context_parts.append(f"Current season: {context.season}")
        
        # Add seasonal implications
        if context.season == "Monsoon":
            context_parts.append("(Heavy rainfall period, high humidity)")
        elif context.season == "Summer":
            context_parts.append("(Hot and dry period, water stress)")
        elif context.season == "Winter":
            context_parts.append("(Cool season, less pest pressure)")
    
    # WEATHER INTEGRATION: Fetch live weather if location provided
    if include_weather and context.location:
        try:
            weather = await weather_service.get_current_weather(context.location)
            if weather:
                weather_summary = weather_service.format_weather_for_context(weather)
                context_parts.append(f"LIVE WEATHER: {weather_summary}")
                
                # Add agricultural advice based on weather
                agri_advice = weather_service.get_agricultural_advice_context(weather)
                if agri_advice:
                    context_parts.append(f"Weather Impact: {agri_advice}")
        except Exception as e:
            logger.warning(f"Could not fetch weather for {context.location}: {str(e)}")
            # Continue without weather data if API fails
    
    # Build final query
    if context_parts:
        context_str = " | ".join(context_parts)
        enhanced_query = f"[Context: {context_str}]\n\nFarmer's Question: {query}"
        return enhanced_query
    
    return query


# Helper function to get Gemini chat instance with enhanced prompts
def get_gemini_chat(language: str = "malayalam", context: Optional[QueryContext] = None):
    """
    Initialize Gemini chat with Phase 4 enhanced prompt engineering
    """
    api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
    
    # Build sophisticated system prompt
    system_message = build_enhanced_system_prompt(language, context)
    
    # Initialize chat with enhanced prompt
    chat = LlmChat(
        api_key=api_key,
        session_id=str(uuid.uuid4()),
        system_message=system_message
    ).with_model("gemini", "gemini-2.0-flash")
    
    return chat


# 1. Unified Query Handler
@api_router.post("/query/ask", response_model=QueryResponse)
async def ask_query(request: QueryRequest):
    """
    Main endpoint for text-based queries.
    Supports Malayalam and English with optional context.
    """
    try:
        query_id = str(uuid.uuid4())
        
        # Build context-aware query with LIVE WEATHER integration
        full_query = await build_context_aware_query(request.query, request.context, include_weather=True)
        
        # Get AI response with enhanced prompt
        chat = get_gemini_chat(request.language, request.context)
        user_message = UserMessage(text=full_query)
        response = await chat.send_message(user_message)
        
        # Save to database
        query_doc = {
            "query_id": query_id,
            "query_text": request.query,
            "query_type": "text",
            "ai_response": response,
            "language": request.language,
            "context": request.context.dict() if request.context else None,
            "timestamp": datetime.now(timezone.utc),
            "feedback_rating": None,
            "feedback_comment": None,
            "escalated": False
        }
        await db.queries.insert_one(query_doc)
        
        return QueryResponse(
            query_id=query_id,
            query=request.query,
            response=response,
            language=request.language,
            timestamp=datetime.now(timezone.utc),
            context=request.context.dict() if request.context else None
        )
        
    except Exception as e:
        logger.error(f"Error in ask_query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")


# 2. Image Upload and Analysis
@api_router.post("/query/upload-image")
async def upload_image_query(
    image: UploadFile = File(...),
    query: str = Form("Analyze this crop image and identify any diseases or issues. Provide recommendations in Malayalam."),
    language: str = Form("malayalam"),
    location: Optional[str] = Form(None),
    crop: Optional[str] = Form(None),
    season: Optional[str] = Form(None)
):
    """
    Endpoint for image-based queries (crop disease detection).
    """
    try:
        query_id = str(uuid.uuid4())
        
        # Read and encode image
        image_data = await image.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Create context
        context = QueryContext(location=location, crop=crop, season=season)
        
        # Enhanced query for image analysis
        if language == "malayalam":
            enhanced_query = """ഈ വിള ചിത്രം വിശകലനം ചെയ്ത് ഇനിപ്പറയുന്ന വിവരങ്ങൾ നൽകുക:

1. വിളയുടെ തരം: ഏത് വിളയാണ്?
2. ആരോഗ്യ നില: വിള ആരോഗ്യകരമാണോ? എന്തെങ്കിലും പ്രശ്നങ്ങൾ കാണുന്നുണ്ടോ?
3. രോഗങ്ങൾ/കീടങ്ങൾ: എന്തെങ്കിലും രോഗലക്ഷണങ്ങളോ കീടബാധയോ ഉണ്ടോ? (മലയാളം പേരോടെ)
4. ചികിത്സാ നിർദ്ദേശങ്ങൾ: 
   - ജൈവ പരിഹാരം (Organic solution)
   - രാസ പരിഹാരം (Chemical solution)
   - ഏകദേശ ചെലവ് (Cost estimate in ₹)
5. പ്രതിരോധ നടപടികൾ: ഇനി എങ്ങനെ തടയാം?
6. കൃഷിഭവൻ സന്ദർശനം: ഗുരുതരമാണെങ്കിൽ അറിയിക്കുക

വ്യക്തവും പ്രായോഗികവുമായ ഉപദേശം മലയാളത്തിൽ നൽകുക."""
        else:
            enhanced_query = """Analyze this crop image and provide:

1. Crop Identification: What crop is this?
2. Health Status: Is the crop healthy? Any visible issues?
3. Diseases/Pests: Any disease symptoms or pest damage? (Include Malayalam names)
4. Treatment Recommendations:
   - Organic solution
   - Chemical solution
   - Cost estimates in ₹
5. Prevention: How to prevent this in future?
6. Escalation: Should farmer visit Krishibhavan?

Provide clear, practical advice."""
        
        # Get AI response with enhanced prompt
        chat = get_gemini_chat(language, context)
        image_content = ImageContent(image_base64=image_base64)
        user_message = UserMessage(text=enhanced_query, file_contents=[image_content])
        response = await chat.send_message(user_message)
        
        # Save to database
        query_doc = {
            "query_id": query_id,
            "query_text": query,
            "query_type": "image",
            "ai_response": response,
            "language": language,
            "context": context.dict(),
            "image_size": len(image_data),
            "timestamp": datetime.now(timezone.utc),
            "feedback_rating": None,
            "escalated": False
        }
        await db.queries.insert_one(query_doc)
        
        return {
            "query_id": query_id,
            "query": query,
            "response": response,
            "language": language,
            "image_size": len(image_data),
            "timestamp": datetime.now(timezone.utc)
        }
        
    except Exception as e:
        logger.error(f"Error in upload_image_query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")


# 3. Audio Upload and Transcription
@api_router.post("/query/upload-audio")
async def upload_audio_query(
    audio: UploadFile = File(...),
    language: str = Form("malayalam"),
    location: Optional[str] = Form(None),
    crop: Optional[str] = Form(None),
    season: Optional[str] = Form(None)
):
    """
    Endpoint for voice queries. Transcribes and responds to Malayalam audio.
    """
    try:
        query_id = str(uuid.uuid4())
        
        # Read audio
        audio_data = await audio.read()
        
        # Save temporarily
        file_ext = audio.filename.split('.')[-1].lower()
        temp_path = f"/tmp/{query_id}.{file_ext}"
        with open(temp_path, 'wb') as f:
            f.write(audio_data)
        
        # Determine MIME type
        mime_type_map = {
            'wav': 'audio/wav',
            'mp3': 'audio/mp3',
            'mpeg': 'audio/mpeg',
            'm4a': 'audio/m4a',
            'webm': 'audio/webm',
            'ogg': 'audio/ogg'
        }
        mime_type = mime_type_map.get(file_ext, 'audio/wav')
        
        # Create context
        context = QueryContext(location=location, crop=crop, season=season)
        
        # Enhanced prompt for audio processing
        if language == "malayalam":
            audio_prompt = """ഈ മലയാളം ഓഡിയോ ശ്രദ്ധിക്കുക:

1. കർഷകന്റെ ചോദ്യം മനസ്സിലാക്കുക
2. കൃഷിയുമായി ബന്ധപ്പെട്ട പ്രശ്നം തിരിച്ചറിയുക
3. വ്യക്തവും പ്രായോഗികവുമായ പരിഹാരം മലയാളത്തിൽ നൽകുക
4. 2-3 പ്രവർത്തന ഘട്ടങ്ങൾ നിർദ്ദേശിക്കുക
5. ചെലവ് കണക്കാക്കുക (₹)
6. ആവശ്യമെങ്കിൽ കൃഷിഭവൻ സന്ദർശനം നിർദ്ദേശിക്കുക

കർഷകന് എളുപ്പത്തിൽ മനസ്സിലാക്കാൻ പറ്റുന്ന രീതിയിൽ ഉത്തരം നൽകുക."""
        else:
            audio_prompt = """Listen to this audio and:

1. Understand the farmer's question
2. Identify the agricultural issue
3. Provide clear, practical solution
4. Suggest 2-3 actionable steps
5. Include cost estimates (₹)
6. Recommend Krishibhavan visit if needed

Provide farmer-friendly advice."""
        
        # Get AI response with enhanced prompt
        chat = get_gemini_chat(language, context)
        audio_content = FileContentWithMimeType(file_path=temp_path, mime_type=mime_type)
        user_message = UserMessage(text=audio_prompt, file_contents=[audio_content])
        response = await chat.send_message(user_message)
        
        # Clean up
        os.remove(temp_path)
        
        # Save to database
        query_doc = {
            "query_id": query_id,
            "query_text": "[Voice Query]",
            "query_type": "audio",
            "ai_response": response,
            "language": language,
            "context": context.dict(),
            "audio_size": len(audio_data),
            "timestamp": datetime.now(timezone.utc),
            "feedback_rating": None,
            "escalated": False
        }
        await db.queries.insert_one(query_doc)
        
        return {
            "query_id": query_id,
            "response": response,
            "language": language,
            "audio_size": len(audio_data),
            "timestamp": datetime.now(timezone.utc)
        }
        
    except Exception as e:
        logger.error(f"Error in upload_audio_query: {str(e)}")
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Audio processing failed: {str(e)}")


# 4. Get Query History
@api_router.get("/queries/history")
async def get_query_history(limit: int = 20):
    """
    Retrieve recent query history.
    """
    try:
        queries = await db.queries.find().sort("timestamp", -1).limit(limit).to_list(limit)
        
        # Format response
        history = []
        for q in queries:
            history.append({
                "query_id": q["query_id"],
                "query_text": q["query_text"],
                "query_type": q["query_type"],
                "response": q["ai_response"][:200] + "..." if len(q["ai_response"]) > 200 else q["ai_response"],
                "language": q["language"],
                "timestamp": q["timestamp"],
                "feedback_rating": q.get("feedback_rating"),
                "escalated": q.get("escalated", False)
            })
        
        return {"history": history, "count": len(history)}
        
    except Exception as e:
        logger.error(f"Error in get_query_history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")


# 5. Submit Feedback
@api_router.post("/query/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit feedback (rating and comment) for a query response.
    """
    try:
        result = await db.queries.update_one(
            {"query_id": feedback.query_id},
            {
                "$set": {
                    "feedback_rating": feedback.rating,
                    "feedback_comment": feedback.comment,
                    "feedback_timestamp": datetime.now(timezone.utc)
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Query not found")
        
        return {"message": "Feedback submitted successfully", "query_id": feedback.query_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in submit_feedback: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Feedback submission failed: {str(e)}")


# 6. Escalate Query
@api_router.post("/query/escalate", response_model=EscalationResponse)
async def escalate_query(escalation: EscalationRequest):
    """
    Escalate a query to local agri officers for complex issues.
    """
    try:
        # Check if query exists
        query = await db.queries.find_one({"query_id": escalation.query_id})
        if not query:
            raise HTTPException(status_code=404, detail="Query not found")
        
        # Create escalation
        escalation_id = str(uuid.uuid4())
        escalation_doc = {
            "escalation_id": escalation_id,
            "query_id": escalation.query_id,
            "query_text": query["query_text"],
            "ai_response": query["ai_response"],
            "reason": escalation.reason,
            "status": "pending",
            "officer_notes": None,
            "created_at": datetime.now(timezone.utc),
            "resolved_at": None
        }
        await db.escalations.insert_one(escalation_doc)
        
        # Mark query as escalated
        await db.queries.update_one(
            {"query_id": escalation.query_id},
            {"$set": {"escalated": True}}
        )
        
        return EscalationResponse(
            escalation_id=escalation_id,
            query_id=escalation.query_id,
            status="pending",
            created_at=datetime.now(timezone.utc)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in escalate_query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Escalation failed: {str(e)}")


# 7. Get Escalations
@api_router.get("/escalations")
async def get_escalations(status: Optional[str] = None):
    """
    Retrieve escalated queries. Filter by status: pending, resolved, all.
    """
    try:
        query_filter = {}
        if status and status != "all":
            query_filter["status"] = status
        
        escalations = await db.escalations.find(query_filter).sort("created_at", -1).to_list(100)
        
        # Format response
        result = []
        for esc in escalations:
            result.append({
                "escalation_id": esc["escalation_id"],
                "query_id": esc["query_id"],
                "query_text": esc["query_text"],
                "reason": esc["reason"],
                "status": esc["status"],
                "created_at": esc["created_at"],
                "resolved_at": esc.get("resolved_at")
            })
        
        return {"escalations": result, "count": len(result)}
        
    except Exception as e:
        logger.error(f"Error in get_escalations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch escalations: {str(e)}")


# ============================================
# MULTI-TURN CONVERSATION ENDPOINTS
# ============================================

@api_router.post("/conversation/session", response_model=SessionResponse)
async def create_session(session_data: SessionCreate):
    """
    Create a new conversation session for multi-turn chat.
    Returns session_id to be used for subsequent queries.
    """
    try:
        session_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        
        session_doc = {
            "session_id": session_id,
            "language": session_data.language,
            "context": session_data.context.dict() if session_data.context else None,
            "messages": [],
            "created_at": now,
            "updated_at": now,
            "active": True
        }
        
        await db.conversations.insert_one(session_doc)
        
        return SessionResponse(
            session_id=session_id,
            created_at=now,
            language=session_data.language,
            message_count=0
        )
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Session creation failed: {str(e)}")


@api_router.get("/conversation/session/{session_id}", response_model=ConversationHistory)
async def get_session_history(session_id: str):
    """
    Retrieve conversation history for a session.
    """
    try:
        session = await db.conversations.find_one({"session_id": session_id})
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        messages = [ConversationMessage(**msg) for msg in session.get("messages", [])]
        
        return ConversationHistory(
            session_id=session["session_id"],
            messages=messages,
            created_at=session["created_at"],
            updated_at=session["updated_at"],
            language=session["language"],
            context=session.get("context")
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving session history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")


@api_router.delete("/conversation/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear/delete a conversation session (for "New Chat" functionality).
    """
    try:
        result = await db.conversations.delete_one({"session_id": session_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {"message": "Session cleared successfully", "session_id": session_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing session: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to clear session: {str(e)}")


@api_router.get("/conversation/sessions/active")
async def get_active_sessions(limit: int = 10):
    """
    Get list of active conversation sessions.
    """
    try:
        sessions = await db.conversations.find(
            {"active": True}
        ).sort("updated_at", -1).limit(limit).to_list(limit)
        
        result = []
        for session in sessions:
            result.append({
                "session_id": session["session_id"],
                "language": session["language"],
                "message_count": len(session.get("messages", [])),
                "created_at": session["created_at"],
                "updated_at": session["updated_at"],
                "last_message": session["messages"][-1]["content"][:100] if session.get("messages") else None
            })
        
        return {"sessions": result, "count": len(result)}
    except Exception as e:
        logger.error(f"Error fetching active sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch sessions: {str(e)}")


# ============================================
# UPDATED QUERY ENDPOINTS WITH SESSION SUPPORT
# ============================================

@api_router.post("/conversation/ask", response_model=QueryResponse)
async def ask_with_conversation(request: QueryRequest, session_id: Optional[str] = None):
    """
    Enhanced query endpoint with multi-turn conversation support.
    If session_id is provided, maintains conversation context.
    """
    try:
        query_id = str(uuid.uuid4())
        
        # Get or create session
        if session_id:
            session = await db.conversations.find_one({"session_id": session_id})
            if not session:
                # Create new session if not found
                session_id = str(uuid.uuid4())
                session = {
                    "session_id": session_id,
                    "language": request.language,
                    "context": request.context.dict() if request.context else None,
                    "messages": [],
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                    "active": True
                }
                await db.conversations.insert_one(session)
        else:
            # Create new session
            session_id = str(uuid.uuid4())
            session = {
                "session_id": session_id,
                "language": request.language,
                "context": request.context.dict() if request.context else None,
                "messages": [],
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
                "active": True
            }
            await db.conversations.insert_one(session)
        
        # Build context-aware query with LIVE WEATHER integration
        full_query = await build_context_aware_query(request.query, request.context, include_weather=True)
        
        # Initialize chat with session history
        api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        system_message = build_enhanced_system_prompt(request.language, request.context)
        
        chat = LlmChat(
            api_key=api_key,
            session_id=session_id,  # Use persistent session_id
            system_message=system_message
        ).with_model("gemini", "gemini-2.0-flash")
        
        # Restore conversation history for context
        if session.get("messages"):
            # Note: LlmChat handles history internally via session_id
            # We're using the same session_id, so Gemini will remember context
            pass
        
        # Send query
        user_message = UserMessage(text=full_query)
        response = await chat.send_message(user_message)
        
        # Save messages to session
        user_msg = {
            "role": "user",
            "content": request.query,
            "timestamp": datetime.now(timezone.utc),
            "query_type": "text",
            "context": request.context.dict() if request.context else None
        }
        
        assistant_msg = {
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now(timezone.utc),
            "query_type": "text"
        }
        
        await db.conversations.update_one(
            {"session_id": session_id},
            {
                "$push": {
                    "messages": {"$each": [user_msg, assistant_msg]}
                },
                "$set": {
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        # Also save to queries collection for history
        query_doc = {
            "query_id": query_id,
            "session_id": session_id,
            "query_text": request.query,
            "query_type": "text",
            "ai_response": response,
            "language": request.language,
            "context": request.context.dict() if request.context else None,
            "timestamp": datetime.now(timezone.utc),
            "feedback_rating": None,
            "feedback_comment": None,
            "escalated": False
        }
        await db.queries.insert_one(query_doc)
        
        return QueryResponse(
            query_id=query_id,
            query=request.query,
            response=response,
            language=request.language,
            timestamp=datetime.now(timezone.utc),
            context=request.context.dict() if request.context else None
        )
        
    except Exception as e:
        logger.error(f"Error in conversation query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")



# ============================================
# WEATHER INTEGRATION ENDPOINTS
# ============================================

class WeatherResponse(BaseModel):
    """Response model for current weather"""
    district: str
    temperature: float
    feels_like: float
    humidity: int
    conditions: str
    description: str
    wind_speed: float
    rain_1h: float
    timestamp: str
    agricultural_advice: Optional[str] = None

class ForecastDay(BaseModel):
    """Daily forecast model"""
    date: str
    day_name: str
    temp_min: float
    temp_max: float
    temp_avg: float
    humidity_avg: int
    conditions: str
    rain_expected: bool
    rain_amount: float
    rain_probability: int

class ForecastResponse(BaseModel):
    """Response model for weather forecast"""
    district: str
    forecast: List[ForecastDay]


@api_router.get("/weather/current/{district}", response_model=WeatherResponse)
async def get_current_weather(district: str):
    """
    Get current weather for a Kerala district.
    Supports all 14 Kerala districts and common aliases.
    
    Examples:
    - /api/weather/current/Thrissur
    - /api/weather/current/Kochi (returns Ernakulam)
    - /api/weather/current/Trivandrum (returns Thiruvananthapuram)
    """
    try:
        weather = await weather_service.get_current_weather(district)
        
        if not weather:
            raise HTTPException(
                status_code=404, 
                detail=f"Weather data not available for district: {district}. "
                       f"Supported districts: {', '.join(list(KERALA_DISTRICTS.keys())[:5])}..."
            )
        
        # Add agricultural advice context
        agricultural_advice = weather_service.get_agricultural_advice_context(weather)
        
        return WeatherResponse(
            district=weather["district"],
            temperature=weather["temperature"],
            feels_like=weather["feels_like"],
            humidity=weather["humidity"],
            conditions=weather["conditions"],
            description=weather["description"],
            wind_speed=weather["wind_speed"],
            rain_1h=weather["rain_1h"],
            timestamp=weather["timestamp"],
            agricultural_advice=agricultural_advice if agricultural_advice else None
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching weather for {district}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather: {str(e)}")


@api_router.get("/weather/forecast/{district}", response_model=ForecastResponse)
async def get_weather_forecast(district: str, days: int = 7):
    """
    Get weather forecast for a Kerala district.
    
    Parameters:
    - district: Kerala district name (or alias)
    - days: Number of forecast days (1-7, default: 7)
    
    Returns 7-day weather forecast with temperature, rain probability, and conditions.
    """
    try:
        if days < 1 or days > 7:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 7")
        
        # Normalize district name first
        normalized_district = weather_service.normalize_district_name(district)
        if not normalized_district:
            raise HTTPException(
                status_code=404,
                detail=f"District '{district}' not found. Supported districts: {', '.join(list(KERALA_DISTRICTS.keys())[:5])}..."
            )
        
        forecast = await weather_service.get_forecast(district, days)
        
        if not forecast:
            raise HTTPException(
                status_code=503,
                detail=f"Weather forecast not available for {district}. Please try again later."
            )
        
        forecast_days = [ForecastDay(**day) for day in forecast]
        
        return ForecastResponse(
            district=normalized_district,
            forecast=forecast_days
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching forecast for {district}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch forecast: {str(e)}")


@api_router.get("/weather/districts")
async def get_kerala_districts():
    """
    Get list of all supported Kerala districts with coordinates.
    Useful for dropdown menus and location selection.
    """
    return {
        "districts": [
            {
                "name": name,
                "coordinates": coords,
                "aliases": [alias for alias, district in DISTRICT_ALIASES.items() if district == name]
            }
            for name, coords in KERALA_DISTRICTS.items()
        ],
        "total": len(KERALA_DISTRICTS)
    }


# ============================================
# ANALYTICS API ENDPOINTS (PHASE 7)
# ============================================

@api_router.get("/analytics/overview")
async def get_analytics_overview(days: int = 30):
    """
    Get comprehensive overview metrics for the dashboard.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    
    Returns:
    - Total queries, average rating, escalation rate, query trends, etc.
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        metrics = await analytics_service.get_overview_metrics(days=days)
        return metrics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting overview metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")


@api_router.get("/analytics/feedback-summary")
async def get_analytics_feedback(days: int = 30):
    """
    Get detailed feedback summary with rating distribution and comments.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    
    Returns:
    - Rating distribution, average ratings by query type, recent comments
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        feedback = await analytics_service.get_feedback_summary(days=days)
        return feedback
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting feedback summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get feedback: {str(e)}")


@api_router.get("/analytics/query-patterns")
async def get_analytics_patterns(days: int = 30, limit: int = 50):
    """
    Analyze query patterns, keywords, and common themes.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    - limit: Maximum queries to analyze (default: 50)
    
    Returns:
    - Top keywords, crop mentions, query categories
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        if limit < 10 or limit > 500:
            raise HTTPException(status_code=400, detail="Limit must be between 10 and 500")
        
        patterns = await analytics_service.get_query_patterns(days=days, limit=limit)
        return patterns
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting query patterns: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze patterns: {str(e)}")


@api_router.get("/analytics/low-rated-queries")
async def get_low_rated_queries(threshold: int = 3, days: int = 30, limit: int = 20):
    """
    Get queries with low ratings that need expert review.
    
    Parameters:
    - threshold: Rating threshold (default: 3, shows ratings < 3)
    - days: Number of days to analyze (default: 30)
    - limit: Maximum queries to return (default: 20)
    
    Returns:
    - List of low-rated queries with details for expert review
    """
    try:
        if threshold < 1 or threshold > 5:
            raise HTTPException(status_code=400, detail="Threshold must be between 1 and 5")
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        if limit < 1 or limit > 100:
            raise HTTPException(status_code=400, detail="Limit must be between 1 and 100")
        
        queries = await analytics_service.get_low_rated_queries(
            threshold=threshold, 
            days=days, 
            limit=limit
        )
        return queries
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting low-rated queries: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get queries: {str(e)}")


@api_router.get("/analytics/escalation-trends")
async def get_escalation_trends(days: int = 30):
    """
    Analyze escalation patterns, trends, and reasons.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    
    Returns:
    - Escalation counts, status breakdown, daily trends, top reasons
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        trends = await analytics_service.get_escalation_trends(days=days)
        return trends
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting escalation trends: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get trends: {str(e)}")


@api_router.get("/analytics/district-wise")
async def get_district_analytics(days: int = 30):
    """
    Get district-wise query and performance analytics.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    
    Returns:
    - Query counts, ratings, and escalation rates by Kerala district
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        analytics = await analytics_service.get_district_wise_analytics(days=days)
        return analytics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting district analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")


@api_router.get("/analytics/crop-wise")
async def get_crop_analytics(days: int = 30):
    """
    Get crop-wise query and performance analytics.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    
    Returns:
    - Query counts, ratings, and escalation rates by crop type
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        analytics = await analytics_service.get_crop_wise_analytics(days=days)
        return analytics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting crop analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")


@api_router.get("/analytics/common-queries")
async def get_common_queries(days: int = 30, limit: int = 20):
    """
    Get most frequently asked queries.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    - limit: Maximum queries to return (default: 20)
    
    Returns:
    - List of common queries with frequency counts and ratings
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        if limit < 5 or limit > 100:
            raise HTTPException(status_code=400, detail="Limit must be between 5 and 100")
        
        queries = await analytics_service.get_common_queries(days=days, limit=limit)
        return queries
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting common queries: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get queries: {str(e)}")


@api_router.post("/analytics/calculate-daily")
async def trigger_daily_calculation():
    """
    Manually trigger daily metrics calculation (typically run as scheduled job).
    This endpoint can be used for testing or manual refresh.
    
    Returns:
    - Calculation status and timestamp
    """
    try:
        result = await analytics_service.calculate_daily_metrics()
        return result
    except Exception as e:
        logger.error(f"Error calculating daily metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate metrics: {str(e)}")


@api_router.delete("/analytics/cache/clear")
async def clear_analytics_cache():
    """
    Clear all analytics cache to force fresh calculations.
    Useful for debugging or after data corrections.
    
    Returns:
    - Number of cache entries deleted
    """
    try:
        result = await db.analytics_cache.delete_many({})
        return {
            "message": "Analytics cache cleared",
            "deleted_count": result.deleted_count,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")


# ============================================
# PHASE 9: KNOWLEDGE BASE MANAGEMENT SYSTEM
# ============================================

# Knowledge Base Models
class KnowledgeBaseEntry(BaseModel):
    entry_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str  # "pest", "disease", "fertilizer", "irrigation", "general"
    crop: str  # "Coconut", "Rubber", "Pepper", "Banana", "Rice", "Vegetables"
    topic: str  # e.g., "Red Palm Weevil"
    malayalam_name: Optional[str] = None  # e.g., "ചെങ്കണ്ണൻ"
    symptoms: List[str] = []
    treatments: Dict[str, List[str]] = Field(default_factory=dict)  # {"organic": [...], "chemical": [...]}
    cost_range: Optional[str] = None  # e.g., "₹200-500"
    season_specific: Dict[str, str] = Field(default_factory=dict)  # {"monsoon": "advice", "summer": "advice"}
    district_specific: Dict[str, str] = Field(default_factory=dict)  # {"Wayanad": "specific advice"}
    expert_verified: bool = False
    created_by: Optional[str] = "system"
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    version: int = 1
    status: str = "draft"  # "draft", "approved", "archived"

class KnowledgeEntryCreate(BaseModel):
    category: str
    crop: str
    topic: str
    malayalam_name: Optional[str] = None
    symptoms: List[str] = []
    treatments: Dict[str, List[str]] = Field(default_factory=dict)
    cost_range: Optional[str] = None
    season_specific: Dict[str, str] = Field(default_factory=dict)
    district_specific: Dict[str, str] = Field(default_factory=dict)
    created_by: Optional[str] = "expert"
    status: str = "draft"

class KnowledgeEntryUpdate(BaseModel):
    category: Optional[str] = None
    crop: Optional[str] = None
    topic: Optional[str] = None
    malayalam_name: Optional[str] = None
    symptoms: Optional[List[str]] = None
    treatments: Optional[Dict[str, List[str]]] = None
    cost_range: Optional[str] = None
    season_specific: Optional[Dict[str, str]] = None
    district_specific: Optional[Dict[str, str]] = None
    status: Optional[str] = None

class ExpertReview(BaseModel):
    review_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query_id: str
    original_query: str
    ai_response: str
    expert_response: str
    expert_id: Optional[str] = "expert"
    expert_name: Optional[str] = "Agricultural Expert"
    rating_given: int  # 1-5
    improvements_suggested: List[str] = []
    approved_for_knowledge_base: bool = False
    reviewed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "pending"  # "pending", "approved", "rejected"

class ExpertReviewCreate(BaseModel):
    query_id: str
    expert_response: str
    expert_id: Optional[str] = "expert"
    expert_name: Optional[str] = "Agricultural Expert"
    rating_given: int
    improvements_suggested: List[str] = []
    approved_for_knowledge_base: bool = False

class KnowledgeVersion(BaseModel):
    version_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    entry_id: str
    version_number: int
    changes: str
    changed_by: Optional[str] = "expert"
    changed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    previous_data: Dict[str, Any]


# ============================================
# KNOWLEDGE BASE CRUD ENDPOINTS
# ============================================

@api_router.get("/knowledge/entries")
async def get_knowledge_entries(
    category: Optional[str] = None,
    crop: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    Get all knowledge base entries with optional filters.
    
    Query Parameters:
    - category: Filter by category (pest, disease, fertilizer, irrigation, general)
    - crop: Filter by crop name
    - status: Filter by status (draft, approved, archived)
    - limit: Number of entries to return (default: 20)
    - offset: Number of entries to skip (default: 0)
    
    Returns: List of knowledge entries
    """
    try:
        query = {}
        if category:
            query["category"] = category
        if crop:
            query["crop"] = crop
        if status:
            query["status"] = status
        else:
            # By default, don't show archived entries
            query["status"] = {"$ne": "archived"}
        
        entries = await db.knowledge_base.find(query).sort("updated_at", -1).skip(offset).limit(limit).to_list(limit)
        total_count = await db.knowledge_base.count_documents(query)
        
        # Convert to response format
        for entry in entries:
            entry["_id"] = str(entry["_id"])
        
        return {
            "entries": entries,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Error fetching knowledge entries: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch entries: {str(e)}")


@api_router.get("/knowledge/entry/{entry_id}")
async def get_knowledge_entry(entry_id: str):
    """
    Get a single knowledge base entry by ID.
    
    Path Parameters:
    - entry_id: The unique ID of the knowledge entry
    
    Returns: Knowledge entry details
    """
    try:
        entry = await db.knowledge_base.find_one({"entry_id": entry_id})
        if not entry:
            raise HTTPException(status_code=404, detail="Knowledge entry not found")
        
        entry["_id"] = str(entry["_id"])
        return entry
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching knowledge entry: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch entry: {str(e)}")


@api_router.post("/knowledge/entry")
async def create_knowledge_entry(entry: KnowledgeEntryCreate):
    """
    Create a new knowledge base entry.
    
    Request Body: KnowledgeEntryCreate
    
    Returns: Created knowledge entry with entry_id
    """
    try:
        # Create entry object
        entry_data = entry.dict()
        entry_obj = KnowledgeBaseEntry(**entry_data)
        
        # Insert into database
        await db.knowledge_base.insert_one(entry_obj.dict())
        
        return {
            "message": "Knowledge entry created successfully",
            "entry_id": entry_obj.entry_id,
            "entry": entry_obj.dict()
        }
    except Exception as e:
        logger.error(f"Error creating knowledge entry: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create entry: {str(e)}")


@api_router.put("/knowledge/entry/{entry_id}")
async def update_knowledge_entry(entry_id: str, update_data: KnowledgeEntryUpdate, changes: Optional[str] = "Updated entry"):
    """
    Update an existing knowledge base entry.
    Creates a version snapshot before updating.
    
    Path Parameters:
    - entry_id: The unique ID of the knowledge entry
    
    Request Body: KnowledgeEntryUpdate
    
    Query Parameters:
    - changes: Description of changes made (optional)
    
    Returns: Updated knowledge entry
    """
    try:
        # Get existing entry
        existing_entry = await db.knowledge_base.find_one({"entry_id": entry_id})
        if not existing_entry:
            raise HTTPException(status_code=404, detail="Knowledge entry not found")
        
        # Create version snapshot
        current_version = existing_entry.get("version", 1)
        if isinstance(current_version, str):
            current_version = int(current_version)
        
        version_data = KnowledgeVersion(
            entry_id=entry_id,
            version_number=current_version,
            changes=changes,
            changed_by=update_data.dict().get("updated_by", "expert"),
            previous_data={k: v for k, v in existing_entry.items() if k != "_id"}
        )
        await db.knowledge_versions.insert_one(version_data.dict())
        
        # Update entry
        update_fields = {k: v for k, v in update_data.dict().items() if v is not None}
        update_fields["updated_at"] = datetime.now(timezone.utc)
        update_fields["version"] = current_version + 1
        
        await db.knowledge_base.update_one(
            {"entry_id": entry_id},
            {"$set": update_fields}
        )
        
        # Get updated entry
        updated_entry = await db.knowledge_base.find_one({"entry_id": entry_id})
        updated_entry["_id"] = str(updated_entry["_id"])
        
        return {
            "message": "Knowledge entry updated successfully",
            "entry": updated_entry,
            "version": update_fields["version"]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating knowledge entry: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update entry: {str(e)}")


@api_router.delete("/knowledge/entry/{entry_id}")
async def delete_knowledge_entry(entry_id: str):
    """
    Soft delete (archive) a knowledge base entry.
    
    Path Parameters:
    - entry_id: The unique ID of the knowledge entry
    
    Returns: Success message
    """
    try:
        # Check if entry exists
        entry = await db.knowledge_base.find_one({"entry_id": entry_id})
        if not entry:
            raise HTTPException(status_code=404, detail="Knowledge entry not found")
        
        # Soft delete by setting status to archived
        await db.knowledge_base.update_one(
            {"entry_id": entry_id},
            {"$set": {"status": "archived", "updated_at": datetime.now(timezone.utc)}}
        )
        
        return {
            "message": "Knowledge entry archived successfully",
            "entry_id": entry_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error archiving knowledge entry: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to archive entry: {str(e)}")


@api_router.get("/knowledge/versions/{entry_id}")
async def get_knowledge_versions(entry_id: str):
    """
    Get version history for a knowledge base entry.
    
    Path Parameters:
    - entry_id: The unique ID of the knowledge entry
    
    Returns: List of versions with changes
    """
    try:
        versions = await db.knowledge_versions.find({"entry_id": entry_id}).sort("changed_at", -1).to_list(100)
        
        for version in versions:
            version["_id"] = str(version["_id"])
        
        return {
            "entry_id": entry_id,
            "versions": versions,
            "total_versions": len(versions)
        }
    except Exception as e:
        logger.error(f"Error fetching versions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch versions: {str(e)}")


# ============================================
# EXPERT REVIEW QUEUE ENDPOINTS
# ============================================

@api_router.get("/knowledge/review-queue")
async def get_review_queue(
    status: str = "pending",
    rating_threshold: int = 3,
    limit: int = 20,
    offset: int = 0
):
    """
    Get queries that need expert review.
    Returns low-rated queries that don't have expert reviews yet.
    
    Query Parameters:
    - status: Filter by review status (default: pending)
    - rating_threshold: Maximum rating to consider (default: 3)
    - limit: Number of queries to return (default: 20)
    - offset: Number to skip (default: 0)
    
    Returns: List of queries needing review
    """
    try:
        # Find queries with low ratings
        query_filter = {
            "feedback_rating": {"$lte": rating_threshold, "$exists": True}
        }
        
        queries = await db.queries.find(query_filter).sort("timestamp", -1).skip(offset).limit(limit).to_list(limit)
        
        # For each query, check if it already has an expert review
        review_queue = []
        for query in queries:
            query["_id"] = str(query["_id"])
            
            # Check if expert review exists
            existing_review = await db.expert_reviews.find_one({"query_id": query["query_id"]})
            
            if not existing_review:
                review_queue.append({
                    "query_id": query["query_id"],
                    "query": query["query_text"],
                    "response": query["ai_response"],
                    "language": query["language"],
                    "rating": query.get("feedback_rating", 0),
                    "feedback_comment": query.get("feedback_comment", ""),
                    "context": query.get("context", {}),
                    "timestamp": query["timestamp"],
                    "has_expert_review": False
                })
            else:
                # Include queries with pending reviews
                if status == "all" or existing_review.get("status") == status:
                    review_queue.append({
                        "query_id": query["query_id"],
                        "query": query["query_text"],
                        "response": query["ai_response"],
                        "language": query["language"],
                        "rating": query.get("feedback_rating", 0),
                        "feedback_comment": query.get("feedback_comment", ""),
                        "context": query.get("context", {}),
                        "timestamp": query["timestamp"],
                        "has_expert_review": True,
                        "review_status": existing_review.get("status", "pending")
                    })
        
        total_count = len(review_queue)
        
        return {
            "queue": review_queue,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Error fetching review queue: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch review queue: {str(e)}")


@api_router.post("/knowledge/expert-response")
async def submit_expert_review(review: ExpertReviewCreate):
    """
    Submit an expert review for a query.
    
    Request Body: ExpertReviewCreate
    
    Returns: Created expert review
    """
    try:
        # Get the original query
        query = await db.queries.find_one({"query_id": review.query_id})
        if not query:
            raise HTTPException(status_code=404, detail="Query not found")
        
        # Create expert review object
        review_data = review.dict()
        review_data["original_query"] = query["query_text"]
        review_data["ai_response"] = query["ai_response"]
        
        expert_review = ExpertReview(**review_data)
        
        # Insert into database
        await db.expert_reviews.insert_one(expert_review.dict())
        
        return {
            "message": "Expert review submitted successfully",
            "review_id": expert_review.review_id,
            "review": expert_review.dict()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting expert review: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to submit review: {str(e)}")


@api_router.put("/knowledge/approve-review/{review_id}")
async def approve_expert_review(review_id: str, approved: bool = True):
    """
    Approve or reject an expert review.
    
    Path Parameters:
    - review_id: The unique ID of the expert review
    
    Query Parameters:
    - approved: Whether to approve (true) or reject (false) the review
    
    Returns: Updated review status
    """
    try:
        # Check if review exists
        review = await db.expert_reviews.find_one({"review_id": review_id})
        if not review:
            raise HTTPException(status_code=404, detail="Expert review not found")
        
        # Update status
        new_status = "approved" if approved else "rejected"
        await db.expert_reviews.update_one(
            {"review_id": review_id},
            {"$set": {"status": new_status}}
        )
        
        return {
            "message": f"Expert review {new_status} successfully",
            "review_id": review_id,
            "status": new_status
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving review: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to approve review: {str(e)}")


@api_router.get("/knowledge/my-reviews")
async def get_my_reviews(
    expert_id: Optional[str] = "expert",
    status: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    Get reviews submitted by a specific expert.
    
    Query Parameters:
    - expert_id: ID of the expert (default: "expert")
    - status: Filter by status (pending, approved, rejected)
    - limit: Number of reviews to return (default: 20)
    - offset: Number to skip (default: 0)
    
    Returns: List of expert's reviews
    """
    try:
        query = {"expert_id": expert_id}
        if status:
            query["status"] = status
        
        reviews = await db.expert_reviews.find(query).sort("reviewed_at", -1).skip(offset).limit(limit).to_list(limit)
        total_count = await db.expert_reviews.count_documents(query)
        
        for review in reviews:
            review["_id"] = str(review["_id"])
        
        return {
            "reviews": reviews,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Error fetching expert reviews: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch reviews: {str(e)}")


# ============================================
# SEARCH & FILTER ENDPOINT
# ============================================

@api_router.get("/knowledge/search")
async def search_knowledge_base(
    q: str,
    crop: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 20
):
    """
    Search knowledge base entries.
    
    Query Parameters:
    - q: Search query (searches in topic, symptoms, treatments)
    - crop: Filter by crop
    - category: Filter by category
    - limit: Number of results (default: 20)
    
    Returns: List of matching knowledge entries
    """
    try:
        # Build search query
        search_filter = {
            "$or": [
                {"topic": {"$regex": q, "$options": "i"}},
                {"malayalam_name": {"$regex": q, "$options": "i"}},
                {"symptoms": {"$regex": q, "$options": "i"}},
            ],
            "status": {"$ne": "archived"}
        }
        
        if crop:
            search_filter["crop"] = crop
        if category:
            search_filter["category"] = category
        
        results = await db.knowledge_base.find(search_filter).limit(limit).to_list(limit)
        
        for result in results:
            result["_id"] = str(result["_id"])
        
        return {
            "query": q,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        logger.error(f"Error searching knowledge base: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to search: {str(e)}")


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
