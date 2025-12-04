import os

def check_env():
    if not os.path.exists('.env'):
        print("MISSING: .env file")
        return

    placeholders = ["your_", "...", "sk_live_", "whsec_", "price_"]
    # specific checks for known placeholders in .env.example
    
    with open('.env', 'r') as f:
        lines = f.readlines()

    missing_or_placeholder = []
    
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
            
        key, val = line.split('=', 1)
        val = val.strip()
        
        is_placeholder = False
        if not val:
            is_placeholder = True
        elif "your_" in val.lower() and "password" in key.lower(): # specific check for password placeholders
             is_placeholder = True
        elif val == "sk_live_..." or val == "whsec_..." or val.startswith("price_..."):
             is_placeholder = True
        elif key == "MOONDEV_API_KEY" and val == "your_key_here":
             is_placeholder = True
             
        if is_placeholder:
            missing_or_placeholder.append(key)

    if missing_or_placeholder:
        print("ATTENTION_NEEDED: The following variables seem to have placeholder values:")
        for key in missing_or_placeholder:
            print(f"- {key}")
            
    required_keys = [
        "STRIPE_SECRET_KEY",
        "STRIPE_WEBHOOK_SECRET",
        "PRICE_ID_PRO",
        "PRICE_ID_TEAM",
        "PRICE_ID_ENTERPRISE"
    ]
    
    present_keys = [line.split('=')[0].strip() for line in lines if '=' in line and not line.startswith('#')]
    missing_keys = [key for key in required_keys if key not in present_keys]
    
    if missing_keys:
        print("\nMISSING_KEYS: The following required keys are missing from .env:")
        for key in missing_keys:
            print(f"- {key}")
            
    if not missing_or_placeholder and not missing_keys:
        print("SUCCESS: No obvious placeholders or missing keys found.")

if __name__ == "__main__":
    check_env()
