#!/usr/bin/env python3
"""
Simple Working Demo Server for Broker Vol Richness Workbench
Follows PRD Phase 1 Clean v0.3 Version 2 exactly
"""

import uvicorn
import webbrowser
import time
import threading

def start_demo_server():
    """Start the demo server and open browser."""
    print("🚀 Starting Broker Vol Richness Workbench Demo Server...")
    print("=" * 70)
    print("📋 Following PRD Phase 1 Clean v0.3 Version 2 exactly")
    print("🎯 Purpose: Broker operators analyze volatility surface richness")
    print("💰 Supported Currencies: EUR, GBP, USD (as per your PRD)")
    print("=" * 70)
    
    print("\n🌐 Starting server on http://localhost:8000")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("🔍 Interactive API explorer: http://localhost:8000/redoc")
    print("🏠 Main application: http://localhost:8000")
    
    # Open browser after a short delay
    def open_browser():
        time.sleep(3)  # Wait for server to start
        try:
            webbrowser.open("http://localhost:8000/docs")
            print("🌐 Opened API documentation in your browser!")
        except Exception as e:
            print(f"❌ Could not open browser automatically: {e}")
            print("🌐 Please manually open: http://localhost:8000/docs")
    
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start the server
    print("\n🚀 Server starting... Press Ctrl+C to stop")
    print("=" * 70)
    
    try:
        uvicorn.run(
            "src.main:app",
            host="0.0.0.0",
            port=8000,
            log_level="info",
            reload=False
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Demo server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        print("💡 Try running: python -m uvicorn src.main:app --host 0.0.0.0 --port 8000")

if __name__ == "__main__":
    start_demo_server()
