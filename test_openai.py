
#!/usr/bin/env python3
"""
Test OpenAI API connectivity directly
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_openai():
    """Test OpenAI API directly"""
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("❌ OPENAI_API_KEY environment variable not found!")
        return False
    
    print(f"✅ API Key found: {api_key[:10]}...{api_key[-4:]}")
    
    try:
        client = OpenAI(api_key=api_key)
        
        print("🔄 Testing OpenAI API call...")
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a test assistant."},
                {"role": "user", "content": "Say 'Hello World' with attitude."}
            ],
            max_tokens=50,
            temperature=0.7
        )
        
        result = response.choices[0].message.content.strip()
        print(f"✅ OpenAI API working! Response: {result}")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API Error: {type(e).__name__}: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 Testing OpenAI API Connection...")
    success = test_openai()
    
    if success:
        print("\n🎉 OpenAI is working! Mongo Tom should be able to generate roasts.")
    else:
        print("\n💥 OpenAI test failed! Check your API key and network connection.")
