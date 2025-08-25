#!/usr/bin/env python3
"""
Setup script for Groq integration.
This script helps configure and test the Groq chat service.
"""

import os
import sys
import asyncio
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import groq
        print("✅ Groq client installed")
    except ImportError:
        print("❌ Groq client not installed. Installing...")
        os.system("pip install groq")
    
    try:
        import dotenv
        print("✅ python-dotenv installed")
    except ImportError:
        print("❌ python-dotenv not installed. Installing...")
        os.system("pip install python-dotenv")

def check_config():
    """Check if configuration is properly set up."""
    config_file = Path("config/groq.env")
    
    if not config_file.exists():
        print("❌ Configuration file not found at config/groq.env")
        return False
    
    # Load and check the configuration
    from dotenv import load_dotenv
    load_dotenv(config_file)
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not found in configuration")
        return False
    
    if api_key == "your_groq_api_key_here":
        print("❌ Please update the API key in config/groq.env")
        return False
    
    print("✅ Configuration loaded successfully")
    print(f"   Model: {os.getenv('GROQ_MODEL', 'llama3-70b-8192')}")
    print(f"   Base URL: {os.getenv('GROQ_BASE', 'https://api.groq.com')}")
    return True

async def test_groq_connection():
    """Test the Groq connection."""
    try:
        from src.services.chat.chat_service import ChatService
        
        print("\n🧪 Testing Groq connection...")
        chat_service = ChatService()
        
        # Test with a simple message
        test_messages = [{"role": "user", "content": "Hello, can you explain what SABR is in volatility modeling?"}]
        
        print("   Sending test message...")
        response = await chat_service.get_chat_completion(test_messages, max_tokens=100)
        
        print("✅ Groq connection successful!")
        print(f"   Response: {response[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ Groq connection failed: {str(e)}")
        return False

def main():
    """Main setup function."""
    print("🚀 Setting up Groq integration for Derived Analytics")
    print("=" * 60)
    
    # Check dependencies
    print("\n1. Checking dependencies...")
    check_dependencies()
    
    # Check configuration
    print("\n2. Checking configuration...")
    if not check_config():
        print("\n❌ Configuration check failed. Please fix the issues above.")
        return False
    
    # Test connection
    print("\n3. Testing Groq connection...")
    try:
        success = asyncio.run(test_groq_connection())
        if success:
            print("\n🎉 Setup completed successfully!")
            print("\nNext steps:")
            print("1. Start your backend: python src/main.py")
            print("2. Start your frontend: cd frontend && npm run dev")
            print("3. Navigate to the 'AI Chat' tab in your application")
            return True
        else:
            print("\n❌ Setup failed. Please check the error messages above.")
            return False
    except Exception as e:
        print(f"\n❌ Setup failed with error: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
