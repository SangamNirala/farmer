"""
Sample Data Generator for Analytics Testing
Creates realistic test data for queries, feedback, and escalations
"""

import asyncio
import random
from datetime import datetime, timedelta, timezone
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
import uuid

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')


# Sample data templates
MALAYALAM_QUERIES = [
    "വാഴയിലെ ഇല പുള്ളി രോഗം എന്താണ്?",
    "തെങ്ങിന് എത്ര വെള്ളം ആവശ്യമാണ്?",
    "കുരുമുളകിലെ പാദരോഗം എങ്ങനെ തടയാം?",
    "നെല്ല് കൃഷിക്ക് ഏത് വളമാണ് നല്ലത്?",
    "റബ്ബർ വൃക്ഷത്തിന്റെ രോഗങ്ങൾ എന്തൊക്കെയാണ്?",
    "പച്ചക്കറി കൃഷിയിൽ ജൈവവളം എങ്ങനെ ഉപയോഗിക്കാം?",
    "വാഴ കൃഷിക്ക് എത്ര ചെലവ് വരും?",
    "തെങ്ങിലെ കീടങ്ങളെ എങ്ങനെ നശിപ്പിക്കാം?",
    "മഴക്കാലത്ത് കുരുമുളകിന് എന്ത് പ്രത്യേക പരിചരണം?",
    "നെല്ല് കൃഷിയിൽ പുതിയ സാങ്കേതികവിദ്യകൾ എന്തൊക്കെ?",
    "വാഴയുടെ വാട്ടം രോഗം എങ്ങനെ കണ്ടുപിടിക്കാം?",
    "തെങ്ങിന് വേനൽക്കാലത്ത് എത്ര വെള്ളം കൊടുക്കണം?",
    "കുരുമുളക് ചെടിയുടെ വളർച്ച വർദ്ധിപ്പിക്കാൻ എന്ത് ചെയ്യണം?",
    "പച്ചക്കറി കൃഷിക്ക് സർക്കാർ സഹായം ലഭിക്കുമോ?",
    "റബ്ബർ ചെടിയുടെ പരിപാലനം എങ്ങനെ?",
]

ENGLISH_QUERIES = [
    "What is the best fertilizer for coconut trees?",
    "How to prevent pest attacks in banana plantation?",
    "What are the symptoms of foot rot disease in pepper?",
    "How much water does rice cultivation need?",
    "What is the cost of rubber cultivation per acre?",
    "How to use organic farming methods for vegetables?",
    "What pesticide is good for coconut beetle control?",
    "How to identify leaf spot disease in banana?",
    "What are the government schemes for farmers in Kerala?",
    "How to improve soil fertility naturally?",
    "What is the best season for pepper planting?",
    "How to control weeds in rice fields?",
    "What are the modern techniques in banana cultivation?",
    "How to get crop insurance in Kerala?",
    "What is the market price of rubber today?",
]

MALAYALAM_RESPONSES = [
    "വാഴയിലെ ഇല പുള്ളി രോഗം (Sigatoka) ഒരു കുമിൾ രോഗമാണ്. ചികിത്സ: 1) കാർബൻഡാസിം 2ഗ്രാം/ലിറ്റർ വെള്ളം 2) Pseudomonas fluorescens (ജൈവം) 3) രോഗം ബാധിച്ച ഇലകൾ നീക്കം ചെയ്യുക. ചെലവ്: ₹300-500. കൃഷിഭവൻ സഹായം ആവശ്യമെങ്കിൽ സമീപിക്കുക.",
    "തെങ്ങിന് വേനൽക്കാലത്ത് 20-50 ലിറ്റർ വെള്ളം/ആഴ്ച ആവശ്യമാണ്. മഴക്കാലത്ത് 10-20 ലിറ്റർ മതി. വളം: N:P:K = 1:0.5:2 അനുപാതം, വർഷത്തിൽ 1.3 കിലോ/ചെടി. മൾച്ചിംഗ് വഴി ജലസംരക്ഷണം സാധ്യം.",
    "കുരുമുളകിലെ പാദരോഗം തടയാൻ: 1) നല്ല ജലനിർഗമനം ഉറപ്പാക്കുക 2) Trichoderma ഉപയോഗിക്കുക 3) Bordeaux mixture സ്പ്രേ ചെയ്യുക. ജൈവമാർഗം: വേപ്പെണ്ണ, ട്രൈക്കോഡെർമ. ചെലവ്: ₹200-400.",
]

ENGLISH_RESPONSES = [
    "For coconut trees, use NPK fertilizer with 1:0.5:2 ratio. Apply 1.3kg per palm per year in 3 splits. Organic option: 25kg compost + 5kg neem cake per tree. Cost: ₹400-600 per tree/year. Regular soil testing recommended.",
    "To prevent banana pest attacks: 1) Use neem oil spray (5ml/liter) 2) Remove dried leaves regularly 3) Apply Pseudomonas fluorescens. Chemical option: Chlorpyrifos 2ml/liter. Cost: ₹250-500. Contact Krishibhavan if infestation is severe.",
    "Pepper foot rot symptoms: yellowing leaves, wilting, root blackening. Treatment: 1) Improve drainage 2) Apply Trichoderma 3) Bordeaux mixture spray. Organic: neem cake + bio-fungicide. Cost: ₹300-500. Prevention is key.",
]

KERALA_DISTRICTS = [
    "Thiruvananthapuram", "Kollam", "Pathanamthitta", "Alappuzha", "Kottayam",
    "Idukki", "Ernakulam", "Thrissur", "Palakkad", "Malappuram",
    "Kozhikode", "Wayanad", "Kannur", "Kasaragod"
]

CROPS = ["Coconut", "Rubber", "Pepper", "Banana", "Rice", "Vegetables", "Cardamom", "Coffee", "Tea", "Cashew"]

SEASONS = ["Summer", "Monsoon", "Winter"]

QUERY_TYPES = ["text", "image", "audio"]

ESCALATION_REASONS = [
    "Complex disease identification needed",
    "Requires soil testing recommendation",
    "Need expert opinion on treatment",
    "Unusual pest problem",
    "Crop damage assessment required",
    "Government scheme eligibility query",
    "Severe infestation - immediate help needed",
    "Contradictory symptoms observed",
    "Need financial assistance guidance",
    "Organic farming certification query"
]


async def generate_sample_queries(db, count: int = 100, days_back: int = 30):
    """
    Generate sample queries with realistic data distribution
    """
    print(f"Generating {count} sample queries...")
    
    queries = []
    now = datetime.now(timezone.utc)
    
    for i in range(count):
        # Random timestamp within last N days
        days_ago = random.randint(0, days_back)
        hours_ago = random.randint(0, 23)
        timestamp = now - timedelta(days=days_ago, hours=hours_ago)
        
        # Language distribution (70% Malayalam, 30% English)
        language = "malayalam" if random.random() < 0.7 else "english"
        
        # Query text and response
        if language == "malayalam":
            query_text = random.choice(MALAYALAM_QUERIES)
            response = random.choice(MALAYALAM_RESPONSES)
        else:
            query_text = random.choice(ENGLISH_QUERIES)
            response = random.choice(ENGLISH_RESPONSES)
        
        # Query type (80% text, 15% image, 5% audio)
        rand_val = random.random()
        if rand_val < 0.8:
            query_type = "text"
        elif rand_val < 0.95:
            query_type = "image"
        else:
            query_type = "audio"
        
        # Context (70% have location, 60% have crop, 50% have season)
        context = {}
        if random.random() < 0.7:
            context["location"] = random.choice(KERALA_DISTRICTS)
        if random.random() < 0.6:
            context["crop"] = random.choice(CROPS)
        if random.random() < 0.5:
            context["season"] = random.choice(SEASONS)
        
        # Feedback (60% of queries have feedback)
        feedback_rating = None
        feedback_comment = None
        feedback_timestamp = None
        
        if random.random() < 0.6:
            # Rating distribution (skewed towards positive)
            rating_rand = random.random()
            if rating_rand < 0.15:  # 15% poor (1-2)
                feedback_rating = random.choice([1, 2])
            elif rating_rand < 0.30:  # 15% average (3)
                feedback_rating = 3
            elif rating_rand < 0.65:  # 35% good (4)
                feedback_rating = 4
            else:  # 35% excellent (5)
                feedback_rating = 5
            
            feedback_timestamp = timestamp + timedelta(minutes=random.randint(5, 120))
            
            # 30% of feedback has comments
            if random.random() < 0.3:
                if feedback_rating <= 2:
                    feedback_comment = random.choice([
                        "Not helpful", "Wrong information", "Need more details",
                        "Didn't solve my problem", "വളരെ മോശം"
                    ])
                elif feedback_rating >= 4:
                    feedback_comment = random.choice([
                        "Very helpful", "Excellent advice", "Problem solved",
                        "Thank you", "വളരെ നന്നായി"
                    ])
        
        # Escalation (5% of queries are escalated, mostly low-rated ones)
        escalated = False
        if feedback_rating and feedback_rating <= 2:
            escalated = random.random() < 0.3  # 30% of low-rated queries escalated
        else:
            escalated = random.random() < 0.02  # 2% of other queries escalated
        
        query_doc = {
            "query_id": str(uuid.uuid4()),
            "query_text": query_text,
            "query_type": query_type,
            "ai_response": response,
            "language": language,
            "context": context if context else None,
            "timestamp": timestamp,
            "feedback_rating": feedback_rating,
            "feedback_comment": feedback_comment,
            "feedback_timestamp": feedback_timestamp,
            "escalated": escalated
        }
        
        queries.append(query_doc)
    
    # Insert in batches
    batch_size = 50
    for i in range(0, len(queries), batch_size):
        batch = queries[i:i + batch_size]
        await db.queries.insert_many(batch)
        print(f"Inserted {min(i + batch_size, len(queries))}/{len(queries)} queries")
    
    print(f"✓ Generated {len(queries)} sample queries")
    return queries


async def generate_sample_escalations(db, queries, count: int = 10):
    """
    Generate sample escalations from queries
    """
    print(f"Generating {count} sample escalations...")
    
    # Filter escalated queries
    escalated_queries = [q for q in queries if q.get("escalated")]
    
    if not escalated_queries:
        print("No escalated queries found. Skipping escalation generation.")
        return []
    
    escalations = []
    sample_queries = random.sample(escalated_queries, min(count, len(escalated_queries)))
    
    for query in sample_queries:
        # Status distribution (50% pending, 30% resolved, 20% in-progress)
        status_rand = random.random()
        if status_rand < 0.5:
            status = "pending"
            resolved_at = None
        elif status_rand < 0.8:
            status = "resolved"
            resolved_at = query["timestamp"] + timedelta(days=random.randint(1, 7))
        else:
            status = "in-progress"
            resolved_at = None
        
        escalation_doc = {
            "escalation_id": str(uuid.uuid4()),
            "query_id": query["query_id"],
            "query_text": query["query_text"],
            "ai_response": query["ai_response"],
            "reason": random.choice(ESCALATION_REASONS),
            "status": status,
            "officer_notes": "Expert review completed" if status == "resolved" else None,
            "created_at": query["timestamp"] + timedelta(hours=1),
            "resolved_at": resolved_at
        }
        
        escalations.append(escalation_doc)
    
    if escalations:
        await db.escalations.insert_many(escalations)
        print(f"✓ Generated {len(escalations)} sample escalations")
    
    return escalations


async def generate_sample_conversations(db, count: int = 20):
    """
    Generate sample multi-turn conversations
    """
    print(f"Generating {count} sample conversation sessions...")
    
    conversations = []
    now = datetime.now(timezone.utc)
    
    for i in range(count):
        days_ago = random.randint(0, 30)
        created_at = now - timedelta(days=days_ago)
        
        # Generate 2-5 messages per conversation
        num_messages = random.randint(2, 5)
        messages = []
        
        language = "malayalam" if random.random() < 0.7 else "english"
        
        for j in range(num_messages):
            if j % 2 == 0:  # User message
                query = random.choice(MALAYALAM_QUERIES if language == "malayalam" else ENGLISH_QUERIES)
                messages.append({
                    "role": "user",
                    "content": query,
                    "timestamp": created_at + timedelta(minutes=j * 5),
                    "query_type": "text"
                })
            else:  # Assistant message
                response = random.choice(MALAYALAM_RESPONSES if language == "malayalam" else ENGLISH_RESPONSES)
                messages.append({
                    "role": "assistant",
                    "content": response,
                    "timestamp": created_at + timedelta(minutes=j * 5 + 1),
                    "query_type": "text"
                })
        
        context = {}
        if random.random() < 0.7:
            context["location"] = random.choice(KERALA_DISTRICTS)
        if random.random() < 0.6:
            context["crop"] = random.choice(CROPS)
        
        conversation_doc = {
            "session_id": str(uuid.uuid4()),
            "language": language,
            "context": context if context else None,
            "messages": messages,
            "created_at": created_at,
            "updated_at": created_at + timedelta(minutes=len(messages) * 5),
            "active": random.random() < 0.3  # 30% still active
        }
        
        conversations.append(conversation_doc)
    
    if conversations:
        await db.conversations.insert_many(conversations)
        print(f"✓ Generated {len(conversations)} sample conversations")
    
    return conversations


async def clear_existing_data(db):
    """
    Clear existing test data (optional)
    """
    response = input("Clear existing queries, escalations, and conversations? (yes/no): ")
    if response.lower() == 'yes':
        print("Clearing existing data...")
        await db.queries.delete_many({})
        await db.escalations.delete_many({})
        await db.conversations.delete_many({})
        await db.analytics_cache.delete_many({})
        print("✓ Existing data cleared")


async def main():
    """
    Main function to generate all sample data
    """
    print("=" * 60)
    print("Sample Data Generator for Analytics Testing")
    print("=" * 60)
    
    # Connect to database
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    print("\nConnected to database:", os.environ['DB_NAME'])
    
    # Clear existing data (optional)
    await clear_existing_data(db)
    
    # Generate data
    print("\n" + "=" * 60)
    print("Generating sample data...")
    print("=" * 60 + "\n")
    
    # Generate queries (main data source)
    queries = await generate_sample_queries(db, count=150, days_back=30)
    
    # Generate escalations
    await generate_sample_escalations(db, queries, count=15)
    
    # Generate conversations
    await generate_sample_conversations(db, count=25)
    
    print("\n" + "=" * 60)
    print("Data generation complete!")
    print("=" * 60)
    
    # Show summary
    total_queries = await db.queries.count_documents({})
    total_escalations = await db.escalations.count_documents({})
    total_conversations = await db.conversations.count_documents({})
    
    print(f"\nDatabase Summary:")
    print(f"  • Queries: {total_queries}")
    print(f"  • Escalations: {total_escalations}")
    print(f"  • Conversations: {total_conversations}")
    
    print(f"\nYou can now test the analytics endpoints:")
    print(f"  • GET /api/analytics/overview")
    print(f"  • GET /api/analytics/feedback-summary")
    print(f"  • GET /api/analytics/query-patterns")
    print(f"  • GET /api/analytics/low-rated-queries")
    print(f"  • GET /api/analytics/escalation-trends")
    print(f"  • GET /api/analytics/district-wise")
    print(f"  • GET /api/analytics/crop-wise")
    print(f"  • GET /api/analytics/common-queries")
    
    print("\n" + "=" * 60)
    
    client.close()


if __name__ == "__main__":
    asyncio.run(main())
