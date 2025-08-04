#!/usr/bin/env python3
"""
Setup script for Ganda-Gemma 2G Platform
Helps with initial setup and configuration
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def check_redis():
    """Check if Redis is available"""
    try:
        result = subprocess.run(['redis-cli', 'ping'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0 and 'PONG' in result.stdout:
            print("✅ Redis is running")
            return True
        else:
            print("❌ Redis is not responding")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Redis is not installed or not running")
        print("Install Redis: https://redis.io/download")
        return False

def create_env_file():
    """Create .env file from template if it doesn't exist"""
    env_file = Path('.env')
    env_example = Path('.env.example')
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("📝 Please edit .env file with your API keys")
        return True
    else:
        print("❌ .env.example file not found")
        return False

def install_dependencies():
    """Install Python dependencies"""
    try:
        print("📦 Installing Python dependencies...")
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                              check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print(f"Error output: {e.stderr}")
        return False

def test_application():
    """Test if the application starts correctly"""
    try:
        print("🧪 Testing application startup...")
        # Import the app to test basic functionality
        from app import create_app
        app = create_app()
        
        with app.test_client() as client:
            response = client.get('/health')
            if response.status_code == 200:
                print("✅ Application health check passed")
                return True
            else:
                print(f"❌ Health check failed with status: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Application test failed: {e}")
        return False

def display_next_steps():
    """Display next steps for the user"""
    print("\n" + "="*50)
    print("🎉 Setup completed successfully!")
    print("="*50)
    print("\n📋 Next steps:")
    print("1. Edit .env file with your API keys:")
    print("   - Africa's Talking API key")
    print("   - Ganda-Gemma API URL and key")
    
    print("\n2. Start Redis server (if not running):")
    print("   redis-server")
    
    print("\n3. Run the application:")
    print("   python main.py")
    
    print("\n4. Test the endpoints:")
    print("   http://localhost:5000/health")
    print("   http://localhost:5000/admin/")
    
    print("\n5. Configure Africa's Talking webhooks:")
    print("   USSD: http://your-domain.com/api/ussd/")
    print("   SMS: http://your-domain.com/api/sms/")
    
    print("\n📚 Documentation: README.md")
    print("🆘 Support: Check logs and test endpoints")

def main():
    """Main setup function"""
    print("🚀 Ganda-Gemma 2G Platform Setup")
    print("=" * 40)
    
    # Check requirements
    checks = [
        ("Python version", check_python_version),
        ("Redis availability", check_redis),
        ("Environment file", create_env_file),
        ("Dependencies", install_dependencies),
        ("Application test", test_application)
    ]
    
    failed_checks = []
    
    for check_name, check_func in checks:
        print(f"\n🔍 Checking {check_name}...")
        if not check_func():
            failed_checks.append(check_name)
    
    if failed_checks:
        print(f"\n❌ Setup failed. Issues with: {', '.join(failed_checks)}")
        print("Please fix the issues above and run setup again.")
        return False
    else:
        display_next_steps()
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)