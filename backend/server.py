from fastapi import FastAPI, APIRouter, UploadFile, File, Form
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import base64
from emergentintegrations.llm.chat import LlmChat, UserMessage, FileContentWithMimeType, ImageContent


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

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
        
        # Initialize Gemini chat with Malayalam-aware system prompt
        system_message = """You are a Digital Krishi Officer specialized in Kerala agriculture.
Provide advice in Malayalam (മലയാളം) when asked in Malayalam, or English when asked in English.

Knowledge areas:
- Common Kerala crops: Coconut, Rubber, Pepper, Banana, Rice, Vegetables
- Pest management & organic solutions
- Seasonal crop calendars
- Government schemes (PMFBY, PM-KISAN)
- Weather-based advisories

Guidelines:
- Answer in simple Malayalam if query is in Malayalam
- Provide 2-3 actionable steps
- Mention when to consult local Krishibhavan
- Include cost estimates when relevant"""

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-text-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-pro-preview-05-06")
        
        # Send query
        user_message = UserMessage(text=request.query)
        response = await chat.send_message(user_message)
        
        # Save to database for tracking
        test_result = {
            "test_type": "text_generation",
            "query": request.query,
            "response": response,
            "language": request.language,
            "model": "gemini-2.5-pro-preview-05-06",
            "timestamp": datetime.utcnow()
        }
        await db.gemini_tests.insert_one(test_result)
        
        return TextQueryResponse(
            query=request.query,
            response=response,
            language=request.language,
            model_used="gemini-2.5-pro-preview-05-06"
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
        
        # Initialize Gemini chat
        system_message = """You are an expert agricultural pathologist and Digital Krishi Officer.
Analyze crop images and provide diagnosis in Malayalam.

Guidelines:
- Identify the crop type
- Detect diseases, pests, or nutrient deficiencies
- Provide Malayalam names of diseases
- Suggest immediate remedial actions
- Recommend organic and chemical solutions with costs"""

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-vision-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-pro-preview-05-06")
        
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
            "model": "gemini-2.5-pro-preview-05-06",
            "timestamp": datetime.utcnow()
        }
        await db.gemini_tests.insert_one(test_result)
        
        return VisionAnalysisResponse(
            analysis=response,
            model_used="gemini-2.5-pro-preview-05-06",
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
        
        # Initialize Gemini chat
        system_message = """You are a Digital Krishi Officer who helps farmers.
Listen to Malayalam audio queries and provide helpful responses.

Guidelines:
- Transcribe the audio accurately
- Understand the farming question
- Provide clear Malayalam responses
- Give practical, actionable advice"""

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-audio-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-pro-preview-05-06")
        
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
            "model": "gemini-2.5-pro-preview-05-06",
            "timestamp": datetime.utcnow()
        }
        await db.gemini_tests.insert_one(test_result)
        
        return AudioTranscriptionResponse(
            transcription=response,
            model_used="gemini-2.5-pro-preview-05-06",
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
        
        system_message = """You are a Digital Krishi Officer with multimodal capabilities.
Analyze all inputs (text, images, audio) and provide comprehensive advice in Malayalam."""

        chat = LlmChat(
            api_key=api_key,
            session_id=f"test-multimodal-{uuid.uuid4()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-pro-preview-05-06")
        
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
            "model": "gemini-2.5-pro-preview-05-06"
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
