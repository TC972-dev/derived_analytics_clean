#!/usr/bin/env python3
"""
Development startup script for Derived Analytics Stockbot
Starts both FastAPI backend and React frontend
"""

import subprocess
import sys
import os
import time
import signal
import threading
from pathlib import Path


def run_command(cmd, cwd=None, name="Command"):
    """Run a command and handle output."""
    try:
        print(f"🚀 Starting {name}...")
        process = subprocess.Popen(
            cmd,
            cwd=cwd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )

        # Stream output
        for line in process.stdout:
            print(f"[{name}] {line.rstrip()}")

        return process
    except Exception as e:
        print(f"❌ Error starting {name}: {e}")
        return None


def start_backend():
    """Start the FastAPI backend server."""
    backend_cmd = "python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload"
    return run_command(backend_cmd, cwd=".", name="FastAPI Backend")


def start_frontend():
    """Start the React frontend development server."""
    frontend_cmd = "npm --prefix frontend run dev"
    return run_command(frontend_cmd, cwd=".", name="React Frontend")


def ensure_frontend_dependencies():
    """Ensure frontend dependencies are installed to avoid ENOENT from repo root."""
    try:
        node_modules_path = Path("frontend") / "node_modules"
        package_json_path = Path("frontend") / "package.json"
        if not package_json_path.exists():
            print("❌ Error: frontend/package.json not found.")
            return False
        if node_modules_path.exists():
            return True
        print("📦 Installing frontend dependencies (npm install)...")
        completed = subprocess.run(
            "npm --prefix frontend install",
            cwd=".",
            shell=True,
            check=False,
        )
        return completed.returncode == 0
    except Exception as ex:
        print(f"❌ Failed to install frontend dependencies: {ex}")
        return False


def main():
    """Main function to start both servers."""
    print("🎯 Derived Analytics Stockbot - Development Mode")
    print("=" * 50)

    # Check if we're in the right directory
    if not Path("src/main.py").exists():
        print("❌ Error: Please run this script from the project root directory")
        sys.exit(1)

    if not Path("frontend/package.json").exists():
        print("❌ Error: Frontend directory not found. Please ensure the project structure is correct.")
        sys.exit(1)

    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print(
            "⚠️  Warning: Virtual environment not detected. Consider activating it first.")

    print("📋 Starting development servers...")
    print("   Backend:  http://localhost:8000")
    print("   Frontend: http://localhost:5173")
    print("   API Docs: http://localhost:8000/docs")
    print("=" * 50)

    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("❌ Failed to start backend")
        sys.exit(1)

    # Wait a bit for backend to start
    time.sleep(3)

    # Ensure frontend deps, then start frontend
    if not ensure_frontend_dependencies():
        print("❌ Frontend dependency installation failed.")
        backend_process.terminate()
        sys.exit(1)

    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        print("❌ Failed to start frontend")
        backend_process.terminate()
        sys.exit(1)

    print("✅ Both servers started successfully!")
    print("🌐 Open http://localhost:5173 in your browser to view the Stockbot Dashboard")
    print("📊 API documentation available at http://localhost:8000/docs")
    print("=" * 50)
    print("Press Ctrl+C to stop all servers")

    try:
        # Wait for both processes
        while True:
            if backend_process.poll() is not None:
                print("❌ Backend server stopped unexpectedly")
                break
            if frontend_process.poll() is not None:
                print("❌ Frontend server stopped unexpectedly")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")

        # Terminate processes
        if backend_process:
            backend_process.terminate()
            print("✅ Backend server stopped")

        if frontend_process:
            frontend_process.terminate()
            print("✅ Frontend server stopped")

        print("👋 Development servers stopped")


if __name__ == "__main__":
    main()
