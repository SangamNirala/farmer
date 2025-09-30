#!/usr/bin/env python3
import requests
import json

BASE_URL = "https://agribase.preview.emergentagent.com/api"

def test_create_entry():
    payload = {
        "category": "pest",
        "crop": "Coconut",
        "topic": "Red Palm Weevil Debug",
        "malayalam_name": "ചെങ്കണ്ണൻ",
        "symptoms": ["Holes in trunk", "Frass near trunk base"],
        "treatments": {
            "organic": ["Neem oil application"],
            "chemical": ["Chlorpyrifos 20% EC @ 2ml/L"]
        },
        "cost_range": "₹300-800",
        "status": "approved"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/knowledge/entry", json=payload, timeout=30)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Entry ID: {data.get('entry_id')}")
            print(f"Entry ID type: {type(data.get('entry_id'))}")
            
            # Test the string operation that's failing
            entry_id = data.get('entry_id')
            if entry_id:
                entry_preview = str(entry_id)[:8]
                print(f"Entry preview: {entry_preview}")
            
            return data.get('entry_id')
        else:
            print(f"Failed: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_create_entry()