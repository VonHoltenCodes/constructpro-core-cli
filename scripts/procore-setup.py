#!/usr/bin/env python3
"""
Procore CLI Setup Script
Configures both Production and Sandbox environments
"""

import os
import json
from pathlib import Path
import configparser

def setup_procore_environments():
    """Setup both production and sandbox Procore environments"""
    
    config_dir = Path.home() / '.procore'
    config_dir.mkdir(exist_ok=True)
    
    # Get credentials from environment variables
    prod_client_id = os.getenv('PROCORE_PROD_CLIENT_ID')
    prod_client_secret = os.getenv('PROCORE_PROD_CLIENT_SECRET')
    sandbox_client_id = os.getenv('PROCORE_SANDBOX_CLIENT_ID')
    sandbox_client_secret = os.getenv('PROCORE_SANDBOX_CLIENT_SECRET')
    
    # Validate required environment variables
    required_vars = [
        ('PROCORE_PROD_CLIENT_ID', prod_client_id),
        ('PROCORE_PROD_CLIENT_SECRET', prod_client_secret),
        ('PROCORE_SANDBOX_CLIENT_ID', sandbox_client_id),
        ('PROCORE_SANDBOX_CLIENT_SECRET', sandbox_client_secret)
    ]
    
    missing_vars = [var_name for var_name, var_value in required_vars if not var_value]
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   {var}")
        print("\nPlease set these environment variables before running setup:")
        print("export PROCORE_PROD_CLIENT_ID='your_production_client_id'")
        print("export PROCORE_PROD_CLIENT_SECRET='your_production_client_secret'")
        print("export PROCORE_SANDBOX_CLIENT_ID='your_sandbox_client_id'")
        print("export PROCORE_SANDBOX_CLIENT_SECRET='your_sandbox_client_secret'")
        return False
    
    # Create separate config files for each environment
    environments = {
        'production': {
            'client_id': prod_client_id,
            'client_secret': prod_client_secret,
            'base_url': 'https://api.procore.com',
            'auth_url': 'https://login.procore.com',
            'redirect_uri': 'http://localhost:8080'
        },
        'sandbox': {
            'client_id': sandbox_client_id,
            'client_secret': sandbox_client_secret,
            'base_url': 'https://sandbox.procore.com',
            'auth_url': 'https://login-sandbox.procore.com',
            'redirect_uri': 'http://localhost:8080'
        }
    }
    
    # Save each environment config
    for env_name, env_config in environments.items():
        config = configparser.ConfigParser()
        config['auth'] = env_config
        
        config_file = config_dir / f'config.{env_name}.ini'
        with open(config_file, 'w') as f:
            config.write(f)
        os.chmod(config_file, 0o600)  # Secure the config file
        print(f"✓ {env_name.capitalize()} configuration saved to {config_file}")
    
    # Create default symlink to sandbox for testing
    default_config = config_dir / 'config.ini'
    sandbox_config = config_dir / 'config.sandbox.ini'
    
    if default_config.exists():
        default_config.unlink()
    os.symlink(sandbox_config, default_config)
    print(f"\n✓ Default configuration set to: sandbox")
    
    # Create environment switcher script
    switcher_script = """#!/usr/bin/env python3
import sys
import os
from pathlib import Path

def switch_environment(env):
    config_dir = Path.home() / '.procore'
    default_config = config_dir / 'config.ini'
    target_config = config_dir / f'config.{env}.ini'
    
    if not target_config.exists():
        print(f"❌ Environment '{env}' not found")
        print("Available environments: production, sandbox")
        return False
    
    if default_config.exists():
        default_config.unlink()
    
    os.symlink(target_config, default_config)
    print(f"✓ Switched to {env} environment")
    return True

if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ['production', 'sandbox']:
        print("Usage: procore-env [production|sandbox]")
        sys.exit(1)
    
    switch_environment(sys.argv[1])
"""
    
    switcher_path = Path.home() / 'procore-env'
    with open(switcher_path, 'w') as f:
        f.write(switcher_script)
    os.chmod(switcher_path, 0o755)
    print(f"✓ Environment switcher created: {switcher_path}")
    
    print("\n" + "="*50)
    print("PROCORE CLI SETUP COMPLETE!")
    print("="*50)
    print("\nYour credentials have been configured for both environments.")
    print("\n📝 NEXT STEPS:")
    print("1. Authenticate with Procore (currently in sandbox mode):")
    print("   ./procore-cli.py auth")
    print("\n2. To switch environments:")
    print("   ~/procore-env production  # Switch to production")
    print("   ~/procore-env sandbox     # Switch to sandbox")
    print("\n3. Test the connection:")
    print("   ./procore-cli.py companies")
    print("\n⚠️  IMPORTANT: Start with sandbox for testing!")
    
    return True
    
    # Create a quick reference card
    reference = """
# PROCORE CLI QUICK REFERENCE

## Environment Management
~/procore-env sandbox      # Switch to sandbox (testing)
~/procore-env production   # Switch to production (live data)

## Authentication
./procore-cli.py auth      # Authenticate with Procore

## Basic Commands
./procore-cli.py companies                           # List all companies
./procore-cli.py projects --company-id 123          # List projects
./procore-cli.py documents --project-id 456         # List documents
./procore-cli.py rfis --project-id 456             # List RFIs
./procore-cli.py submittals --project-id 456       # List submittals

## Commercial Construction Features
./procore-cli.py dashboard --project-id 456         # Full project dashboard
./procore-cli.py change-orders --project-id 456     # List change orders
./procore-cli.py purchase-orders --project-id 456   # List purchase orders
./procore-cli.py rfi-analysis --project-id 456     # Analyze RFI metrics

## Export for Claude Analysis
./procore-cli.py export --project-id 456 --output-dir my_project

## Document Operations
./procore-cli.py documents --project-id 456 --download 789
./procore-cli.py documents --project-id 456 --upload file.pdf

## Your Credentials Status:
✅ Production Client ID: (configured from environment)
✅ Production Secret: (configured from environment)
✅ Sandbox Client ID: (configured from environment)
✅ Sandbox Secret: (configured from environment)

## Current Environment: SANDBOX (safe for testing)
"""
    
    reference_path = Path.home() / 'procore-reference.txt'
    with open(reference_path, 'w') as f:
        f.write(reference)
    print(f"\n📚 Quick reference saved to: {reference_path}")

if __name__ == '__main__':
    setup_procore_environments()