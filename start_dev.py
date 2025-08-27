#!/usr/bin/env python3
"""
Development startup script for AI Quiz Generator
This script helps start both backend and frontend in development mode
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def print_banner():
    print("\n" + "="*60)
    print("🧠 AI-BASED QUIZ & EXAM GENERATOR")
    print("="*60)
    print("🚀 Development Environment Setup")
    print("-"*60)

def check_requirements():
    """Check if basic requirements are met"""
    print("📋 Checking requirements...")
    
    # Check Python
    try:
        python_version = sys.version.split()[0]
        print(f"✅ Python {python_version}")
    except:
        print("❌ Python not found")
        return False
    
    # Check Node.js
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js {result.stdout.strip()}")
        else:
            print("❌ Node.js not found")
            return False
    except:
        print("❌ Node.js not found")
        return False
    
    # Check if directories exist
    if not Path('backend').exists():
        print("❌ Backend directory not found")
        return False
    
    if not Path('frontend').exists():
        print("❌ Frontend directory not found")
        return False
    
    print("✅ All basic requirements met")
    return True

def setup_backend():
    """Setup backend environment"""
    print("\n🐍 Setting up backend...")
    
    os.chdir('backend')
    
    # Check if requirements.txt exists
    if not Path('requirements.txt').exists():
        print("❌ requirements.txt not found")
        return False
    
    # Install Python dependencies
    print("📦 Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("✅ Python dependencies installed")
    except subprocess.CalledProcessError as e:
        print("❌ Failed to install Python dependencies")
        print(f"Error: {e}")
        return False
    
    # Download spaCy model
    print("🔤 Downloading spaCy model...")
    try:
        subprocess.run([sys.executable, '-m', 'spacy', 'download', 'en_core_web_sm'], 
                      check=True, capture_output=True)
        print("✅ spaCy model downloaded")
    except subprocess.CalledProcessError:
        print("⚠️  spaCy model download failed - will try to continue")
    
    # Check environment file
    if not Path('.env').exists():
        if Path('env_example.txt').exists():
            print("📝 Creating .env file from template...")
            with open('env_example.txt', 'r') as f:
                content = f.read()
            with open('.env', 'w') as f:
                f.write(content)
            print("✅ .env file created")
            print("⚠️  Please edit .env file and add your Gemini API key")
        else:
            print("⚠️  No environment template found")
    
    # Create necessary directories
    Path('static/uploads').mkdir(parents=True, exist_ok=True)
    Path('static/temp').mkdir(parents=True, exist_ok=True)
    print("✅ Upload directories created")
    
    os.chdir('..')
    return True

def setup_frontend():
    """Setup frontend environment"""
    print("\n⚛️  Setting up frontend...")
    
    os.chdir('frontend')
    
    # Check if package.json exists
    if not Path('package.json').exists():
        print("❌ package.json not found")
        return False
    
    # Install Node dependencies
    print("📦 Installing Node.js dependencies...")
    try:
        subprocess.run(['npm', 'install'], check=True, capture_output=True)
        print("✅ Node.js dependencies installed")
    except subprocess.CalledProcessError as e:
        print("❌ Failed to install Node.js dependencies")
        print(f"Error: {e}")
        return False
    
    os.chdir('..')
    return True

def start_servers():
    """Start both backend and frontend servers"""
    print("\n🚀 Starting development servers...")
    
    # Start backend
    print("🐍 Starting Flask backend...")
    backend_process = subprocess.Popen(
        [sys.executable, 'run.py'],
        cwd='backend'
    )
    
    # Wait a bit for backend to start
    time.sleep(3)
    
    # Start frontend
    print("⚛️  Starting React frontend...")
    frontend_process = subprocess.Popen(
        ['npm', 'start'],
        cwd='frontend'
    )
    
    # Wait for frontend to start
    time.sleep(5)
    
    print("\n" + "="*60)
    print("🎉 Development servers started successfully!")
    print("="*60)
    print("🌐 Backend API: http://localhost:5000")
    print("🖥️  Frontend App: http://localhost:3000")
    print("📊 Demo content: demo_content.txt")
    print("-"*60)
    print("⚠️  Press Ctrl+C to stop both servers")
    print("="*60)
    
    # Open browser
    try:
        webbrowser.open('http://localhost:3000')
    except:
        pass
    
    # Wait for user interrupt
    try:
        backend_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping servers...")
        backend_process.terminate()
        frontend_process.terminate()
        print("✅ Servers stopped")

def main():
    """Main function"""
    print_banner()
    
    if not check_requirements():
        print("\n❌ Requirements check failed. Please install missing dependencies.")
        sys.exit(1)
    
    if not setup_backend():
        print("\n❌ Backend setup failed.")
        sys.exit(1)
    
    if not setup_frontend():
        print("\n❌ Frontend setup failed.")
        sys.exit(1)
    
    print("\n✅ Setup completed successfully!")
    
    # Ask user if they want to start servers
    response = input("\n🚀 Start development servers? (y/n): ").lower().strip()
    if response in ['y', 'yes', '']:
        start_servers()
    else:
        print("\n📝 To start servers manually:")
        print("Backend: cd backend && python run.py")
        print("Frontend: cd frontend && npm start")

if __name__ == '__main__':
    main()
