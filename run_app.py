"""
Silver Safe Mat Network System - Launcher Script
루트 디렉토리에서 바로 실행할 수 있는 런처 스크립트
"""

import os
import sys
import subprocess

def main():
    """앱 실행 함수"""
    # dashboard 디렉토리로 이동
    dashboard_dir = os.path.join(os.path.dirname(__file__), 'dashboard')
    
    if not os.path.exists(dashboard_dir):
        print("❌ Error: dashboard directory not found!")
        return
    
    # dashboard 디렉토리에서 streamlit 실행
    os.chdir(dashboard_dir)
    
    print("🚀 Starting Silver Safe Mat Network System...")
    print(f"📁 Working directory: {os.getcwd()}")
    print("🌐 Opening browser at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
