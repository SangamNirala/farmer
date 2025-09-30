"""
Analytics Service for Digital Krishi Officer
Provides aggregation functions, insights, and pattern analysis for queries and feedback
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from collections import Counter
import re

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for analytics aggregation and insights generation"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.cache_ttl = 3600  # 1 hour cache TTL
    
    async def get_cache(self, metric_type: str, params: Dict = None) -> Optional[Dict]:
        """Get cached analytics data if available and fresh"""
        try:
            cache_key = f"{metric_type}_{str(params) if params else 'default'}"
            cache_doc = await self.db.analytics_cache.find_one({"cache_key": cache_key})
            
            if cache_doc:
                # Check if cache is still valid
                cached_at = cache_doc.get("cached_at")
                if cached_at and (datetime.now(timezone.utc) - cached_at).total_seconds() < self.cache_ttl:
                    logger.info(f"Cache hit for {metric_type}")
                    return cache_doc.get("data")
            
            return None
        except Exception as e:
            logger.error(f"Error getting cache: {str(e)}")
            return None
    
    async def set_cache(self, metric_type: str, data: Dict, params: Dict = None):
        """Store analytics data in cache"""
        try:
            cache_key = f"{metric_type}_{str(params) if params else 'default'}"
            await self.db.analytics_cache.update_one(
                {"cache_key": cache_key},
                {
                    "$set": {
                        "cache_key": cache_key,
                        "metric_type": metric_type,
                        "data": data,
                        "cached_at": datetime.now(timezone.utc),
                        "params": params
                    }
                },
                upsert=True
            )
            logger.info(f"Cache updated for {metric_type}")
        except Exception as e:
            logger.error(f"Error setting cache: {str(e)}")
    
    async def get_overview_metrics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get overview metrics for dashboard
        Returns: total queries, avg rating, escalation rate, active sessions, etc.
        """
        # Check cache first
        cached = await self.get_cache("overview", {"days": days})
        if cached:
            return cached
        
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Total queries
            total_queries = await self.db.queries.count_documents({
                "timestamp": {"$gte": start_date}
            })
            
            # Average rating
            rating_pipeline = [
                {"$match": {
                    "timestamp": {"$gte": start_date},
                    "feedback_rating": {"$ne": None}
                }},
                {"$group": {
                    "_id": None,
                    "avg_rating": {"$avg": "$feedback_rating"},
                    "total_ratings": {"$sum": 1}
                }}
            ]
            rating_result = await self.db.queries.aggregate(rating_pipeline).to_list(1)
            avg_rating = rating_result[0]["avg_rating"] if rating_result else 0
            total_ratings = rating_result[0]["total_ratings"] if rating_result else 0
            
            # Escalation rate
            escalated_count = await self.db.queries.count_documents({
                "timestamp": {"$gte": start_date},
                "escalated": True
            })
            escalation_rate = (escalated_count / total_queries * 100) if total_queries > 0 else 0
            
            # Query types breakdown
            query_types_pipeline = [
                {"$match": {"timestamp": {"$gte": start_date}}},
                {"$group": {
                    "_id": "$query_type",
                    "count": {"$sum": 1}
                }}
            ]
            query_types = await self.db.queries.aggregate(query_types_pipeline).to_list(10)
            query_types_breakdown = {item["_id"]: item["count"] for item in query_types}
            
            # Language breakdown
            language_pipeline = [
                {"$match": {"timestamp": {"$gte": start_date}}},
                {"$group": {
                    "_id": "$language",
                    "count": {"$sum": 1}
                }}
            ]
            languages = await self.db.queries.aggregate(language_pipeline).to_list(10)
            language_breakdown = {item["_id"]: item["count"] for item in languages}
            
            # Active sessions (last 7 days)
            active_session_date = datetime.now(timezone.utc) - timedelta(days=7)
            active_sessions = await self.db.conversations.count_documents({
                "updated_at": {"$gte": active_session_date},
                "active": True
            })
            
            # Daily query trend (last 7 days)
            daily_trend_pipeline = [
                {"$match": {"timestamp": {"$gte": datetime.now(timezone.utc) - timedelta(days=7)}}},
                {"$group": {
                    "_id": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$timestamp"
                        }
                    },
                    "count": {"$sum": 1}
                }},
                {"$sort": {"_id": 1}}
            ]
            daily_trend = await self.db.queries.aggregate(daily_trend_pipeline).to_list(7)
            daily_trend_data = [{"date": item["_id"], "count": item["count"]} for item in daily_trend]
            
            result = {
                "period_days": days,
                "total_queries": total_queries,
                "average_rating": round(avg_rating, 2) if avg_rating else 0,
                "total_ratings": total_ratings,
                "escalation_rate": round(escalation_rate, 2),
                "escalated_count": escalated_count,
                "query_types": query_types_breakdown,
                "language_breakdown": language_breakdown,
                "active_sessions": active_sessions,
                "daily_trend": daily_trend_data,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            # Cache the result
            await self.set_cache("overview", result, {"days": days})
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting overview metrics: {str(e)}")
            return {
                "error": str(e),
                "total_queries": 0,
                "average_rating": 0,
                "escalation_rate": 0
            }
    
    async def get_feedback_summary(self, days: int = 30) -> Dict[str, Any]:
        """
        Get feedback summary with rating distribution
        """
        cached = await self.get_cache("feedback_summary", {"days": days})
        if cached:
            return cached
        
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Rating distribution
            rating_dist_pipeline = [
                {"$match": {
                    "timestamp": {"$gte": start_date},
                    "feedback_rating": {"$ne": None}
                }},
                {"$group": {
                    "_id": "$feedback_rating",
                    "count": {"$sum": 1}
                }},
                {"$sort": {"_id": 1}}
            ]
            rating_dist = await self.db.queries.aggregate(rating_dist_pipeline).to_list(5)
            rating_distribution = {item["_id"]: item["count"] for item in rating_dist}
            
            # Fill in missing ratings with 0
            for rating in [1, 2, 3, 4, 5]:
                if rating not in rating_distribution:
                    rating_distribution[rating] = 0
            
            # Average rating by query type
            rating_by_type_pipeline = [
                {"$match": {
                    "timestamp": {"$gte": start_date},
                    "feedback_rating": {"$ne": None}
                }},
                {"$group": {
                    "_id": "$query_type",
                    "avg_rating": {"$avg": "$feedback_rating"},
                    "count": {"$sum": 1}
                }}
            ]
            rating_by_type = await self.db.queries.aggregate(rating_by_type_pipeline).to_list(10)
            rating_by_query_type = {
                item["_id"]: {
                    "avg_rating": round(item["avg_rating"], 2),
                    "count": item["count"]
                } for item in rating_by_type
            }
            
            # Feedback with comments
            queries_with_comments = await self.db.queries.count_documents({
                "timestamp": {"$gte": start_date},
                "feedback_comment": {"$ne": None, "$ne": ""}
            })
            
            # Recent feedback comments
            recent_comments_cursor = self.db.queries.find({
                "timestamp": {"$gte": start_date},
                "feedback_comment": {"$ne": None, "$ne": ""}
            }).sort("feedback_timestamp", -1).limit(10)
            
            recent_comments = []
            async for comment in recent_comments_cursor:
                recent_comments.append({
                    "query_id": comment.get("query_id"),
                    "rating": comment.get("feedback_rating"),
                    "comment": comment.get("feedback_comment"),
                    "query_text": comment.get("query_text", "")[:100],
                    "timestamp": comment.get("feedback_timestamp", comment.get("timestamp")).isoformat()
                })
            
            result = {
                "period_days": days,
                "rating_distribution": rating_distribution,
                "rating_by_query_type": rating_by_query_type,
                "queries_with_comments": queries_with_comments,
                "recent_comments": recent_comments,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            await self.set_cache("feedback_summary", result, {"days": days})
            return result
            
        except Exception as e:
            logger.error(f"Error getting feedback summary: {str(e)}")
            return {"error": str(e)}
    
    async def get_query_patterns(self, days: int = 30, limit: int = 50) -> Dict[str, Any]:
        """
        Analyze query patterns and identify common themes
        """
        cached = await self.get_cache("query_patterns", {"days": days, "limit": limit})
        if cached:
            return cached
        
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Get all query texts
            queries_cursor = self.db.queries.find({
                "timestamp": {"$gte": start_date},
                "query_text": {"$ne": "[Voice Query]"}
            }).limit(limit)
            
            query_texts = []
            async for query in queries_cursor:
                query_texts.append(query.get("query_text", "").lower())
            
            # Extract keywords (simple approach - can be enhanced with NLP)
            malayalam_keywords = []
            english_keywords = []
            
            # Simple keyword extraction
            for text in query_texts:
                # Malayalam words (Unicode range for Malayalam)
                malayalam_words = re.findall(r'[\u0D00-\u0D7F]+', text)
                malayalam_keywords.extend(malayalam_words)
                
                # English words
                english_words = re.findall(r'\b[a-zA-Z]{3,}\b', text)
                english_keywords.extend(english_words)
            
            # Count frequency
            malayalam_counter = Counter(malayalam_keywords)
            english_counter = Counter(english_keywords)
            
            # Most common keywords
            top_malayalam = [{"keyword": k, "count": v} for k, v in malayalam_counter.most_common(20)]
            top_english = [{"keyword": k, "count": v} for k, v in english_counter.most_common(20)]
            
            # Crop mentions
            crops = ["coconut", "rubber", "pepper", "banana", "rice", "vegetables", 
                     "തെങ്ങ്", "റബ്ബർ", "കുരുമുളക്", "വാഴ", "നെല്ല്", "പച്ചക്കറി"]
            
            crop_mentions = {}
            for crop in crops:
                count = sum(1 for text in query_texts if crop in text)
                if count > 0:
                    crop_mentions[crop] = count
            
            # Common query phrases
            common_phrases = []
            phrase_patterns = [
                (r'എന്താണ്|what is', 'Definition/Identification'),
                (r'എങ്ങനെ|how to', 'How-to/Process'),
                (r'എത്ര|how much|how many', 'Quantity/Measurement'),
                (r'രോഗം|disease|pest', 'Disease/Pest Issue'),
                (r'വളം|fertilizer', 'Fertilization'),
                (r'വെള്ളം|water|irrigation', 'Irrigation/Water'),
            ]
            
            for pattern, category in phrase_patterns:
                count = sum(1 for text in query_texts if re.search(pattern, text, re.IGNORECASE))
                if count > 0:
                    common_phrases.append({
                        "category": category,
                        "count": count,
                        "percentage": round(count / len(query_texts) * 100, 1) if query_texts else 0
                    })
            
            result = {
                "period_days": days,
                "total_queries_analyzed": len(query_texts),
                "top_malayalam_keywords": top_malayalam,
                "top_english_keywords": top_english,
                "crop_mentions": crop_mentions,
                "query_categories": common_phrases,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            await self.set_cache("query_patterns", result, {"days": days, "limit": limit})
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing query patterns: {str(e)}")
            return {"error": str(e)}
    
    async def get_low_rated_queries(self, threshold: int = 3, days: int = 30, limit: int = 20) -> Dict[str, Any]:
        """
        Get queries with low ratings for expert review
        """
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Find low-rated queries
            low_rated_cursor = self.db.queries.find({
                "timestamp": {"$gte": start_date},
                "feedback_rating": {"$lt": threshold}
            }).sort("feedback_rating", 1).limit(limit)
            
            low_rated_queries = []
            async for query in low_rated_cursor:
                low_rated_queries.append({
                    "query_id": query.get("query_id"),
                    "query_text": query.get("query_text"),
                    "query_type": query.get("query_type"),
                    "response": query.get("ai_response", "")[:300] + "..." if len(query.get("ai_response", "")) > 300 else query.get("ai_response", ""),
                    "rating": query.get("feedback_rating"),
                    "comment": query.get("feedback_comment", ""),
                    "language": query.get("language"),
                    "context": query.get("context"),
                    "escalated": query.get("escalated", False),
                    "timestamp": query.get("timestamp").isoformat()
                })
            
            # Count by rating
            rating_counts = {}
            for rating in [1, 2]:
                count = await self.db.queries.count_documents({
                    "timestamp": {"$gte": start_date},
                    "feedback_rating": rating
                })
                rating_counts[rating] = count
            
            result = {
                "period_days": days,
                "threshold": threshold,
                "total_low_rated": len(low_rated_queries),
                "rating_counts": rating_counts,
                "queries": low_rated_queries,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting low-rated queries: {str(e)}")
            return {"error": str(e)}
    
    async def get_escalation_trends(self, days: int = 30) -> Dict[str, Any]:
        """
        Analyze escalation patterns and trends
        """
        cached = await self.get_cache("escalation_trends", {"days": days})
        if cached:
            return cached
        
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Total escalations
            total_escalations = await self.db.escalations.count_documents({
                "created_at": {"$gte": start_date}
            })
            
            # Escalations by status
            status_pipeline = [
                {"$match": {"created_at": {"$gte": start_date}}},
                {"$group": {
                    "_id": "$status",
                    "count": {"$sum": 1}
                }}
            ]
            status_result = await self.db.escalations.aggregate(status_pipeline).to_list(10)
            escalations_by_status = {item["_id"]: item["count"] for item in status_result}
            
            # Daily escalation trend
            daily_escalation_pipeline = [
                {"$match": {"created_at": {"$gte": start_date}}},
                {"$group": {
                    "_id": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$created_at"
                        }
                    },
                    "count": {"$sum": 1}
                }},
                {"$sort": {"_id": 1}}
            ]
            daily_escalations = await self.db.escalations.aggregate(daily_escalation_pipeline).to_list(days)
            daily_trend = [{"date": item["_id"], "count": item["count"]} for item in daily_escalations]
            
            # Top escalation reasons
            reasons_cursor = self.db.escalations.find({
                "created_at": {"$gte": start_date}
            }).limit(20)
            
            reasons = []
            async for esc in reasons_cursor:
                reasons.append(esc.get("reason", "No reason provided"))
            
            # Count reason frequency (simple keyword approach)
            reason_keywords = []
            for reason in reasons:
                words = re.findall(r'\b[a-zA-Z]{4,}\b', reason.lower())
                reason_keywords.extend(words)
            
            reason_counter = Counter(reason_keywords)
            top_reasons = [{"keyword": k, "count": v} for k, v in reason_counter.most_common(10)]
            
            # Recent escalations
            recent_esc_cursor = self.db.escalations.find({
                "created_at": {"$gte": start_date}
            }).sort("created_at", -1).limit(10)
            
            recent_escalations = []
            async for esc in recent_esc_cursor:
                recent_escalations.append({
                    "escalation_id": esc.get("escalation_id"),
                    "query_text": esc.get("query_text", "")[:100],
                    "reason": esc.get("reason"),
                    "status": esc.get("status"),
                    "created_at": esc.get("created_at").isoformat()
                })
            
            result = {
                "period_days": days,
                "total_escalations": total_escalations,
                "escalations_by_status": escalations_by_status,
                "daily_trend": daily_trend,
                "top_reason_keywords": top_reasons,
                "recent_escalations": recent_escalations,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            await self.set_cache("escalation_trends", result, {"days": days})
            return result
            
        except Exception as e:
            logger.error(f"Error getting escalation trends: {str(e)}")
            return {"error": str(e)}
    
    async def get_district_wise_analytics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get district-wise query and performance analytics
        """
        cached = await self.get_cache("district_wise", {"days": days})
        if cached:
            return cached
        
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Queries by district
            district_pipeline = [
                {"$match": {
                    "timestamp": {"$gte": start_date},
                    "context.location": {"$ne": None}
                }},
                {"$group": {
                    "_id": "$context.location",
                    "total_queries": {"$sum": 1},
                    "avg_rating": {"$avg": "$feedback_rating"},
                    "escalated": {
                        "$sum": {"$cond": [{"$eq": ["$escalated", True]}, 1, 0]}
                    }
                }},
                {"$sort": {"total_queries": -1}}
            ]
            
            district_data = await self.db.queries.aggregate(district_pipeline).to_list(14)  # 14 Kerala districts
            
            district_analytics = []
            for item in district_data:
                district_analytics.append({
                    "district": item["_id"],
                    "total_queries": item["total_queries"],
                    "avg_rating": round(item["avg_rating"], 2) if item["avg_rating"] else 0,
                    "escalated_count": item["escalated"],
                    "escalation_rate": round(item["escalated"] / item["total_queries"] * 100, 1) if item["total_queries"] > 0 else 0
                })
            
            result = {
                "period_days": days,
                "districts": district_analytics,
                "total_districts": len(district_analytics),
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            await self.set_cache("district_wise", result, {"days": days})
            return result
            
        except Exception as e:
            logger.error(f"Error getting district-wise analytics: {str(e)}")
            return {"error": str(e)}
    
    async def get_crop_wise_analytics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get crop-wise query and performance analytics
        """
        cached = await self.get_cache("crop_wise", {"days": days})
        if cached:
            return cached
        
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Queries by crop
            crop_pipeline = [
                {"$match": {
                    "timestamp": {"$gte": start_date},
                    "context.crop": {"$ne": None}
                }},
                {"$group": {
                    "_id": "$context.crop",
                    "total_queries": {"$sum": 1},
                    "avg_rating": {"$avg": "$feedback_rating"},
                    "escalated": {
                        "$sum": {"$cond": [{"$eq": ["$escalated", True]}, 1, 0]}
                    }
                }},
                {"$sort": {"total_queries": -1}}
            ]
            
            crop_data = await self.db.queries.aggregate(crop_pipeline).to_list(20)
            
            crop_analytics = []
            for item in crop_data:
                crop_analytics.append({
                    "crop": item["_id"],
                    "total_queries": item["total_queries"],
                    "avg_rating": round(item["avg_rating"], 2) if item["avg_rating"] else 0,
                    "escalated_count": item["escalated"],
                    "escalation_rate": round(item["escalated"] / item["total_queries"] * 100, 1) if item["total_queries"] > 0 else 0
                })
            
            result = {
                "period_days": days,
                "crops": crop_analytics,
                "total_crops": len(crop_analytics),
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            await self.set_cache("crop_wise", result, {"days": days})
            return result
            
        except Exception as e:
            logger.error(f"Error getting crop-wise analytics: {str(e)}")
            return {"error": str(e)}
    
    async def get_common_queries(self, days: int = 30, limit: int = 20) -> Dict[str, Any]:
        """
        Identify most common queries (grouped by similarity)
        """
        try:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Get all queries with text
            queries_cursor = self.db.queries.find({
                "timestamp": {"$gte": start_date},
                "query_text": {"$ne": "[Voice Query]", "$ne": ""}
            }).limit(200)  # Limit for performance
            
            queries_list = []
            async for query in queries_cursor:
                queries_list.append({
                    "query_id": query.get("query_id"),
                    "query_text": query.get("query_text"),
                    "count": 1,  # Will be aggregated
                    "avg_rating": query.get("feedback_rating", 0),
                    "language": query.get("language")
                })
            
            # Simple grouping by exact match (can be enhanced with similarity algorithms)
            query_groups = {}
            for query in queries_list:
                text_lower = query["query_text"].lower().strip()
                if text_lower in query_groups:
                    query_groups[text_lower]["count"] += 1
                    if query["avg_rating"] and query["avg_rating"] > 0:
                        query_groups[text_lower]["ratings"].append(query["avg_rating"])
                else:
                    query_groups[text_lower] = {
                        "query_text": query["query_text"],
                        "count": 1,
                        "ratings": [query["avg_rating"]] if (query["avg_rating"] and query["avg_rating"] > 0) else [],
                        "language": query["language"]
                    }
            
            # Convert to list and sort by count
            common_queries = []
            for text, data in query_groups.items():
                avg_rating = sum(data["ratings"]) / len(data["ratings"]) if data["ratings"] else 0
                common_queries.append({
                    "query_text": data["query_text"],
                    "count": data["count"],
                    "avg_rating": round(avg_rating, 2),
                    "language": data["language"]
                })
            
            # Sort by count
            common_queries.sort(key=lambda x: x["count"], reverse=True)
            common_queries = common_queries[:limit]
            
            result = {
                "period_days": days,
                "total_unique_queries": len(query_groups),
                "common_queries": common_queries,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting common queries: {str(e)}")
            return {"error": str(e)}
    
    async def calculate_daily_metrics(self):
        """
        Background job to calculate and cache daily metrics
        Should be run once per day
        """
        try:
            logger.info("Starting daily metrics calculation...")
            
            # Calculate and cache all major metrics
            await self.get_overview_metrics(days=30)
            await self.get_feedback_summary(days=30)
            await self.get_query_patterns(days=30)
            await self.get_escalation_trends(days=30)
            await self.get_district_wise_analytics(days=30)
            await self.get_crop_wise_analytics(days=30)
            
            # Store calculation timestamp
            await self.db.analytics_cache.update_one(
                {"cache_key": "last_daily_calculation"},
                {
                    "$set": {
                        "cache_key": "last_daily_calculation",
                        "data": {
                            "calculated_at": datetime.now(timezone.utc).isoformat()
                        },
                        "cached_at": datetime.now(timezone.utc)
                    }
                },
                upsert=True
            )
            
            logger.info("Daily metrics calculation completed successfully")
            return {"status": "success", "calculated_at": datetime.now(timezone.utc).isoformat()}
            
        except Exception as e:
            logger.error(f"Error in daily metrics calculation: {str(e)}")
            return {"status": "error", "error": str(e)}
