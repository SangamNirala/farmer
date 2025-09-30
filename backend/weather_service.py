"""
Weather Service for Kerala Districts
Integrates with OpenWeatherMap API to fetch current weather and forecasts
"""

import os
import httpx
from typing import Dict, Optional, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Kerala District Coordinates (Latitude, Longitude)
KERALA_DISTRICTS = {
    "Thiruvananthapuram": {"lat": 8.5241, "lon": 76.9366},
    "Kollam": {"lat": 8.8932, "lon": 76.6141},
    "Pathanamthitta": {"lat": 9.2648, "lon": 76.7870},
    "Alappuzha": {"lat": 9.4981, "lon": 76.3388},
    "Kottayam": {"lat": 9.5916, "lon": 76.5222},
    "Idukki": {"lat": 9.9186, "lon": 77.1025},
    "Ernakulam": {"lat": 9.9816, "lon": 76.2999},
    "Thrissur": {"lat": 10.5276, "lon": 76.2144},
    "Palakkad": {"lat": 10.7867, "lon": 76.6548},
    "Malappuram": {"lat": 11.0510, "lon": 76.0711},
    "Kozhikode": {"lat": 11.2588, "lon": 75.7804},
    "Wayanad": {"lat": 11.6854, "lon": 76.1320},
    "Kannur": {"lat": 11.8745, "lon": 75.3704},
    "Kasaragod": {"lat": 12.4996, "lon": 75.0058},
}

# District name variations/aliases for better matching
DISTRICT_ALIASES = {
    "trivandrum": "Thiruvananthapuram",
    "tvm": "Thiruvananthapuram",
    "kollam": "Kollam",
    "quilon": "Kollam",
    "pathanamthitta": "Pathanamthitta",
    "alappuzha": "Alappuzha",
    "alleppey": "Alappuzha",
    "kottayam": "Kottayam",
    "idukki": "Idukki",
    "ernakulam": "Ernakulam",
    "kochi": "Ernakulam",
    "cochin": "Ernakulam",
    "thrissur": "Thrissur",
    "trichur": "Thrissur",
    "palakkad": "Palakkad",
    "palghat": "Palakkad",
    "malappuram": "Malappuram",
    "kozhikode": "Kozhikode",
    "calicut": "Kozhikode",
    "wayanad": "Wayanad",
    "kannur": "Kannur",
    "cannanore": "Kannur",
    "kasaragod": "Kasaragod",
    "kasargod": "Kasaragod",
}


class WeatherService:
    """Service to fetch weather data from OpenWeatherMap API"""
    
    def __init__(self):
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self._api_key = None
    
    @property
    def api_key(self):
        """Lazy load API key from environment"""
        if self._api_key is None:
            self._api_key = os.getenv("OPENWEATHER_API_KEY")
            if not self._api_key:
                logger.warning("OPENWEATHER_API_KEY not found in environment variables")
        return self._api_key
    
    def normalize_district_name(self, district: str) -> Optional[str]:
        """Normalize district name to match Kerala districts"""
        if not district:
            return None
        
        district_lower = district.lower().strip()
        
        # Check if it's already a valid district
        for valid_district in KERALA_DISTRICTS.keys():
            if valid_district.lower() == district_lower:
                return valid_district
        
        # Check aliases
        if district_lower in DISTRICT_ALIASES:
            return DISTRICT_ALIASES[district_lower]
        
        # Partial match
        for valid_district in KERALA_DISTRICTS.keys():
            if district_lower in valid_district.lower() or valid_district.lower() in district_lower:
                return valid_district
        
        return None
    
    async def get_current_weather(self, district: str) -> Optional[Dict]:
        """
        Fetch current weather for a Kerala district
        Returns weather data with temperature, humidity, conditions, etc.
        """
        if not self.api_key:
            logger.error("OpenWeatherMap API key not configured")
            return None
        
        # Normalize district name
        normalized_district = self.normalize_district_name(district)
        if not normalized_district:
            logger.warning(f"District '{district}' not found in Kerala districts")
            return None
        
        coords = KERALA_DISTRICTS[normalized_district]
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "lat": coords["lat"],
                        "lon": coords["lon"],
                        "appid": self.api_key,
                        "units": "metric"  # Celsius
                    },
                    timeout=10
                )
                response.raise_for_status()
                
                data = response.json()
                
                # Extract relevant weather information
                weather_info = {
                    "district": normalized_district,
                    "temperature": round(data["main"]["temp"], 1),
                    "feels_like": round(data["main"]["feels_like"], 1),
                    "humidity": data["main"]["humidity"],
                    "pressure": data["main"]["pressure"],
                    "conditions": data["weather"][0]["main"],
                    "description": data["weather"][0]["description"],
                    "wind_speed": round(data["wind"]["speed"] * 3.6, 1),  # Convert m/s to km/h
                    "clouds": data["clouds"]["all"],
                    "visibility": data.get("visibility", 10000) / 1000,  # Convert to km
                    "rain_1h": data.get("rain", {}).get("1h", 0),  # Rain in last hour
                    "timestamp": datetime.fromtimestamp(data["dt"]).isoformat(),
                    "sunrise": datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M"),
                    "sunset": datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M"),
                }
                
                logger.info(f"Fetched weather for {normalized_district}: {weather_info['temperature']}°C, {weather_info['conditions']}")
                return weather_info
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching weather: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error fetching weather: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching weather: {str(e)}")
            return None
    
    async def get_forecast(self, district: str, days: int = 7) -> Optional[List[Dict]]:
        """
        Fetch weather forecast for a Kerala district
        Returns list of daily forecasts (up to 7 days)
        """
        if not self.api_key:
            logger.error("OpenWeatherMap API key not configured")
            return None
        
        # Normalize district name
        normalized_district = self.normalize_district_name(district)
        if not normalized_district:
            logger.warning(f"District '{district}' not found in Kerala districts")
            return None
        
        coords = KERALA_DISTRICTS[normalized_district]
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "lat": coords["lat"],
                        "lon": coords["lon"],
                        "appid": self.api_key,
                        "units": "metric",
                        "cnt": days * 8  # 8 forecasts per day (3-hour intervals)
                    },
                    timeout=10
                )
                response.raise_for_status()
                
                data = response.json()
                
                # Group forecasts by day and extract daily summary
                daily_forecasts = []
                current_date = None
                day_data = []
                
                for item in data["list"]:
                    forecast_date = datetime.fromtimestamp(item["dt"]).date()
                    
                    if current_date != forecast_date:
                        # Process previous day
                        if day_data:
                            daily_forecasts.append(self._process_daily_forecast(current_date, day_data))
                        
                        # Start new day
                        current_date = forecast_date
                        day_data = [item]
                    else:
                        day_data.append(item)
                    
                    # Limit to requested days
                    if len(daily_forecasts) >= days:
                        break
                
                # Process last day
                if day_data and len(daily_forecasts) < days:
                    daily_forecasts.append(self._process_daily_forecast(current_date, day_data))
                
                logger.info(f"Fetched {len(daily_forecasts)}-day forecast for {normalized_district}")
                return daily_forecasts
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching forecast: {e.response.status_code}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error fetching forecast: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching forecast: {str(e)}")
            return None
    
    def _process_daily_forecast(self, date, hourly_data: List[Dict]) -> Dict:
        """Process hourly forecast data into daily summary"""
        temps = [item["main"]["temp"] for item in hourly_data]
        humidities = [item["main"]["humidity"] for item in hourly_data]
        
        # Check for rain
        total_rain = sum(item.get("rain", {}).get("3h", 0) for item in hourly_data)
        rain_probability = sum(1 for item in hourly_data if item.get("rain")) / len(hourly_data)
        
        # Most common weather condition
        conditions = [item["weather"][0]["main"] for item in hourly_data]
        most_common_condition = max(set(conditions), key=conditions.count)
        
        return {
            "date": date.isoformat(),
            "day_name": date.strftime("%A"),
            "temp_min": round(min(temps), 1),
            "temp_max": round(max(temps), 1),
            "temp_avg": round(sum(temps) / len(temps), 1),
            "humidity_avg": round(sum(humidities) / len(humidities)),
            "conditions": most_common_condition,
            "rain_expected": total_rain > 0,
            "rain_amount": round(total_rain, 1),
            "rain_probability": round(rain_probability * 100),
        }
    
    def format_weather_for_context(self, weather: Dict) -> str:
        """
        Format weather data for AI context
        Returns human-readable weather summary
        """
        if not weather:
            return ""
        
        summary = f"Current weather in {weather['district']}: "
        summary += f"{weather['temperature']}°C (feels like {weather['feels_like']}°C), "
        summary += f"Humidity: {weather['humidity']}%, "
        summary += f"{weather['description']}"
        
        if weather['rain_1h'] > 0:
            summary += f", Rain: {weather['rain_1h']}mm in last hour"
        
        if weather['wind_speed'] > 20:
            summary += f", Windy ({weather['wind_speed']} km/h)"
        
        return summary
    
    def get_agricultural_advice_context(self, weather: Dict) -> str:
        """
        Generate agricultural context based on weather
        Provides AI with weather-based recommendations
        """
        if not weather:
            return ""
        
        context_parts = []
        
        # Temperature context
        if weather['temperature'] > 35:
            context_parts.append("High temperature - recommend water stress management")
        elif weather['temperature'] < 15:
            context_parts.append("Low temperature - warn about cold-sensitive crops")
        
        # Humidity context
        if weather['humidity'] > 85:
            context_parts.append("High humidity - increased fungal disease risk")
        elif weather['humidity'] < 40:
            context_parts.append("Low humidity - irrigation may be needed")
        
        # Rain context
        if weather['rain_1h'] > 0:
            context_parts.append("Recent rainfall - avoid spraying pesticides/fungicides")
        
        # Wind context
        if weather['wind_speed'] > 25:
            context_parts.append("Strong winds - delay spraying operations")
        
        # Cloud cover context
        if weather['clouds'] > 80:
            context_parts.append("Overcast conditions - good for transplanting")
        
        return " | ".join(context_parts) if context_parts else ""


# Global weather service instance
weather_service = WeatherService()
