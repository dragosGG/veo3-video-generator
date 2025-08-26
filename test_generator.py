#!/usr/bin/env python3
import os
import sys
import json
import requests
from dotenv import load_dotenv

load_dotenv()

def test_direct_api():
    """Test direct API call without any SDK"""
    api_key = os.getenv('GEMINI_API_KEY')
    print(f"API Key: {api_key[:10]}...{api_key[-5:]}")
    
    url = "https://generativelanguage.googleapis.com/v1beta/models/veo-3.0-generate-preview:predictLongRunning"
    
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    data = {
        "instances": [{
            "prompt": "a cat walking on beach"
        }],
        "parameters": {
            "aspectRatio": "16:9"
        }
    }
    
    print(f"URL: {url}")
    print(f"Headers: {headers}")
    print(f"Data: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(url, headers=headers, json=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Success! Operation ID: {result.get('name')}")
            return result
        else:
            print(f"Error Response: {response.text}")
            return None
    except Exception as e:
        print(f"Exception: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Testing Veo 3 API directly...")
    print("=" * 50)
    test_direct_api()