#!/usr/bin/env python3
"""
🦅 Falcon Finance - Environment Setup Script

This script helps you populate your .env file with the necessary secrets
to run the Falcon Finance stack.
"""

import os
import shutil
from pathlib import Path

# Required variables and their descriptions
REQUIRED_VARS = {
    "STRIPE_SECRET_KEY": "Stripe Secret Key (starts with sk_test_ or sk_live_)",
    "STRIPE_WEBHOOK_SECRET": "Stripe Webhook Secret (starts with whsec_)",
    "PRICE_ID_PRO": "Stripe Price ID for Pro Plan (starts with price_)",
    "PRICE_ID_TEAM": "Stripe Price ID for Team Plan (starts with price_)",
    "PRICE_ID_ENTERPRISE": "Stripe Price ID for Enterprise Plan (starts with price_)",
    "ALERTS_DISCORD_WEBHOOK_URL": "Discord Webhook URL for Alerts",
}

def setup_env():
    print("\n🦅 Falcon Finance Environment Setup")
    print("==================================")
    
    root_dir = Path(__file__).resolve().parents[1]
    env_path = root_dir / ".env"
    example_path = root_dir / ".env.example"
    
    # Check if .env exists
    if not env_path.exists():
        print("⚠️  .env file not found.")
        if example_path.exists():
            print("Creating from .env.example...")
            shutil.copy(example_path, env_path)
        else:
            print("❌ .env.example not found! Cannot proceed.")
            return

    # Read existing .env
    env_vars = {}
    with open(env_path, "r") as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, val = line.strip().split("=", 1)
                env_vars[key] = val

    print("\n📝 Let's configure your secrets.")
    print("   Press Enter to keep existing values.\n")

    updated = False
    
    for key, desc in REQUIRED_VARS.items():
        current_val = env_vars.get(key, "")
        
        # Mask current value for display
        display_val = current_val
        if len(current_val) > 8:
            display_val = f"{current_val[:4]}...{current_val[-4:]}"
        elif current_val:
            display_val = "***"
            
        print(f"👉 {key}")
        print(f"   {desc}")
        user_input = input(f"   [{display_val}]: ").strip()
        
        if user_input:
            env_vars[key] = user_input
            updated = True
            
            # Basic validation
            if key.startswith("STRIPE_SECRET") and not user_input.startswith("sk_"):
                print("   ⚠️  Warning: Stripe Secret Key usually starts with 'sk_'")
            if key.startswith("STRIPE_WEBHOOK") and not user_input.startswith("whsec_"):
                print("   ⚠️  Warning: Stripe Webhook Secret usually starts with 'whsec_'")
            if key.startswith("PRICE_ID") and not user_input.startswith("price_"):
                print("   ⚠️  Warning: Price ID usually starts with 'price_'")

    if updated:
        print("\n💾 Saving changes to .env...")
        with open(env_path, "w") as f:
            for key, val in env_vars.items():
                f.write(f"{key}={val}\n")
        print("✅ Done!")
    else:
        print("\nno changes made.")

    print("\n🚀 You are ready to deploy! Run: ./deploy.sh")

if __name__ == "__main__":
    setup_env()
