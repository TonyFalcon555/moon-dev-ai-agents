import os
import sys
import requests
import subprocess
from dotenv import load_dotenv
from termcolor import cprint
from pathlib import Path

# Load environment
load_dotenv()

def check_mark(success):
    return "✅" if success else "❌"

def check_ollama():
    print("\n1. Checking Ollama (Local AI)...")
    try:
        # Check if installed
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            cprint(f"{check_mark(True)} Ollama is installed: {result.stdout.strip()}", "green")
            
            # Check if running
            try:
                response = requests.get("http://localhost:11434/api/tags")
                if response.status_code == 200:
                    cprint(f"{check_mark(True)} Ollama server is running", "green")
                    
                    # Check for llama3.2 model
                    models = [m['name'] for m in response.json().get('models', [])]
                    if 'llama3.2:latest' in models or 'llama3.2' in models:
                        cprint(f"{check_mark(True)} Model 'llama3.2' is available", "green")
                    else:
                        cprint(f"{check_mark(False)} Model 'llama3.2' missing. Run: ollama pull llama3.2", "yellow")
                else:
                    cprint(f"{check_mark(False)} Ollama server returned status {response.status_code}", "red")
            except requests.exceptions.ConnectionError:
                cprint(f"{check_mark(False)} Ollama server is NOT running. Run 'ollama serve' in a new terminal.", "red")
        else:
            cprint(f"{check_mark(False)} Ollama binary not found. Install from ollama.com", "red")
    except FileNotFoundError:
        cprint(f"{check_mark(False)} Ollama binary not found. Install from ollama.com", "red")

def check_env_vars():
    print("\n2. Checking Environment Variables (.env)...")
    required_vars = [
        "STRIPE_SECRET_KEY",
        "STRIPE_WEBHOOK_SECRET",
    ]
    
    # Optional but recommended for specific features
    ai_vars = ["OPENAI_KEY", "ANTHROPIC_KEY"]
    
    all_good = True
    
    for var in required_vars:
        val = os.getenv(var)
        if val and not val.startswith("your_") and len(val) > 10:
            cprint(f"{check_mark(True)} {var} is set", "green")
        else:
            cprint(f"{check_mark(False)} {var} is missing or default", "red")
            all_good = False
            
    # Check at least one AI source
    ai_configured = False
    for var in ai_vars:
        val = os.getenv(var)
        if val and not val.startswith("your_") and len(val) > 10:
            cprint(f"{check_mark(True)} {var} is set (Optional)", "green")
            ai_configured = True
            
    if not ai_configured:
        cprint("⚠️  No cloud AI keys found. Ensure Ollama is working for local AI.", "yellow")

    return all_good

def check_directories():
    print("\n3. Checking Project Directories...")
    dirs = [
        "src/data",
        "src/data/rbi",
        "src/data/video",
    ]
    
    for d in dirs:
        path = Path(d)
        if path.exists():
            if os.access(path, os.W_OK):
                cprint(f"{check_mark(True)} Directory exists and writable: {d}", "green")
            else:
                cprint(f"{check_mark(False)} Directory exists but NOT writable: {d}", "red")
        else:
            try:
                path.mkdir(parents=True, exist_ok=True)
                cprint(f"{check_mark(True)} Created directory: {d}", "green")
            except Exception as e:
                cprint(f"{check_mark(False)} Failed to create {d}: {e}", "red")

def main():
    cprint("\n🦅 Falcon Finance System Verification", "cyan", attrs=["bold"])
    print("="*40)
    
    check_ollama()
    check_env_vars()
    check_directories()
    
    print("\n" + "="*40)
    cprint("Verification Complete", "cyan")

if __name__ == "__main__":
    main()
