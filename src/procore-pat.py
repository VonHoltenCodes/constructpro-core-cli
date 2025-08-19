#!/usr/bin/env python3
"""
Procore CLI with Personal Access Token
Alternative authentication method
"""

import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime

class ProcorePAT:
    """Procore API client using Personal Access Token"""
    
    def __init__(self, access_token=None):
        self.base_url = "https://api.procore.com"
        self.session = requests.Session()
        
        # Try to load token from file
        self.token_file = Path.home() / '.procore' / 'personal_token.txt'
        if access_token:
            self.access_token = access_token
            self.save_token(access_token)
        else:
            self.access_token = self.load_token()
        
        if self.access_token:
            self.session.headers.update({
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            })
    
    def save_token(self, token):
        """Save token to file"""
        self.token_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.token_file, 'w') as f:
            f.write(token)
        os.chmod(self.token_file, 0o600)
        print(f"✓ Token saved to {self.token_file}")
    
    def load_token(self):
        """Load token from file"""
        if self.token_file.exists():
            with open(self.token_file, 'r') as f:
                return f.read().strip()
        return None
    
    def setup_token(self):
        """Interactive setup for Personal Access Token"""
        print("\n🔐 PROCORE PERSONAL ACCESS TOKEN SETUP")
        print("="*50)
        print("\nTo get a Personal Access Token:")
        print("1. Log into Procore (https://app.procore.com)")
        print("2. Click your profile icon (top right)")
        print("3. Go to 'My Profile'")
        print("4. Click 'Personal Access Tokens' in left menu")
        print("5. Click 'Create New Token'")
        print("6. Give it a name like 'CLI Access'")
        print("7. Select these permissions:")
        print("   - Read for all resources you need")
        print("   - Write for resources you'll modify")
        print("8. Click 'Create' and copy the token")
        print("\n⚠️  IMPORTANT: You can only see the token once!")
        print("")
        
        token = input("Paste your Personal Access Token here: ").strip()
        
        if not token:
            print("❌ No token provided")
            return False
        
        self.access_token = token
        self.save_token(token)
        self.session.headers.update({
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        })
        
        # Test the token
        print("\nTesting token...")
        response = self.session.get(f"{self.base_url}/rest/v1.0/me")
        
        if response.status_code == 200:
            user = response.json()
            print(f"\n✅ Authentication successful!")
            print(f"Logged in as: {user.get('name', 'Unknown')}")
            print(f"Email: {user.get('email_address', 'Unknown')}")
            return True
        else:
            print(f"\n❌ Token validation failed: {response.status_code}")
            print("Please check your token and try again")
            return False
    
    def api_request(self, method, endpoint, **kwargs):
        """Make API request"""
        if not self.access_token:
            print("❌ No access token configured. Run setup first.")
            return None
        
        url = f"{self.base_url}/{endpoint}"
        response = self.session.request(method, url, **kwargs)
        return response
    
    # ========== API Methods ==========
    
    def get_me(self):
        """Get current user info"""
        response = self.api_request('GET', 'rest/v1.0/me')
        if response and response.status_code == 200:
            user = response.json()
            print(f"Name: {user.get('name')}")
            print(f"Email: {user.get('email_address')}")
            print(f"Company: {user.get('company', {}).get('name')}")
            return user
        return None
    
    def list_companies(self):
        """List all companies"""
        response = self.api_request('GET', 'rest/v1.0/companies')
        if response and response.status_code == 200:
            companies = response.json()
            print("\n=== COMPANIES ===")
            for company in companies:
                print(f"\nID: {company['id']}")
                print(f"Name: {company['name']}")
                print(f"Active: {company.get('is_active', 'N/A')}")
            return companies
        else:
            print(f"Error: {response.status_code if response else 'No response'}")
        return []
    
    def list_projects(self, company_id):
        """List all projects for a company"""
        response = self.api_request('GET', f'rest/v1.0/companies/{company_id}/projects')
        if response and response.status_code == 200:
            projects = response.json()
            print(f"\n=== PROJECTS (Company {company_id}) ===")
            for project in projects:
                print(f"\nID: {project['id']}")
                print(f"Name: {project['name']}")
                print(f"Number: {project.get('project_number', 'N/A')}")
                print(f"Status: {project.get('status', 'N/A')}")
                print(f"Address: {project.get('address', 'N/A')}")
                print(f"City: {project.get('city', 'N/A')}")
                print(f"Start Date: {project.get('start_date', 'N/A')}")
                print(f"End Date: {project.get('completion_date', 'N/A')}")
            return projects
        else:
            print(f"Error: {response.status_code if response else 'No response'}")
        return []
    
    def get_project(self, project_id):
        """Get project details"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}')
        if response and response.status_code == 200:
            project = response.json()
            print(json.dumps(project, indent=2))
            return project
        return None
    
    def list_rfis(self, project_id):
        """List RFIs for a project"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/rfis')
        if response and response.status_code == 200:
            rfis = response.json()
            print(f"\n=== RFIs (Project {project_id}) ===")
            for rfi in rfis:
                print(f"\nRFI #{rfi.get('number', 'N/A')}")
                print(f"Subject: {rfi.get('subject', 'N/A')}")
                print(f"Status: {rfi.get('status', 'N/A')}")
                print(f"Created: {rfi.get('created_at', 'N/A')[:10]}")
                print(f"Due: {rfi.get('due_date', 'N/A')}")
            return rfis
        else:
            print(f"Error: {response.status_code if response else 'No response'}")
        return []
    
    def list_submittals(self, project_id):
        """List submittals for a project"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/submittals')
        if response and response.status_code == 200:
            submittals = response.json()
            print(f"\n=== SUBMITTALS (Project {project_id}) ===")
            for sub in submittals:
                print(f"\nSubmittal #{sub.get('number', 'N/A')}")
                print(f"Title: {sub.get('title', 'N/A')}")
                print(f"Status: {sub.get('status', 'N/A')}")
                print(f"Type: {sub.get('submittal_type', 'N/A')}")
                print(f"Spec Section: {sub.get('spec_section', 'N/A')}")
            return submittals
        else:
            print(f"Error: {response.status_code if response else 'No response'}")
        return []
    
    def export_project(self, project_id, output_dir="procore_export"):
        """Export project data for analysis"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        print(f"\n📊 Exporting Project {project_id}...")
        
        # Get project info
        print("Getting project details...")
        project = self.get_project(project_id)
        if project:
            with open(output_path / 'project.json', 'w') as f:
                json.dump(project, f, indent=2)
        
        # Get RFIs
        print("Getting RFIs...")
        rfis = self.list_rfis(project_id)
        if rfis:
            with open(output_path / 'rfis.json', 'w') as f:
                json.dump(rfis, f, indent=2)
        
        # Get Submittals
        print("Getting submittals...")
        submittals = self.list_submittals(project_id)
        if submittals:
            with open(output_path / 'submittals.json', 'w') as f:
                json.dump(submittals, f, indent=2)
        
        print(f"\n✅ Export complete: {output_path}")
        return output_path


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Procore CLI using Personal Access Token')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Setup command
    subparsers.add_parser('setup', help='Configure Personal Access Token')
    
    # Me command
    subparsers.add_parser('me', help='Get current user info')
    
    # Companies command
    subparsers.add_parser('companies', help='List all companies')
    
    # Projects command
    proj_parser = subparsers.add_parser('projects', help='List projects')
    proj_parser.add_argument('--company-id', required=True, help='Company ID')
    
    # RFIs command
    rfi_parser = subparsers.add_parser('rfis', help='List RFIs')
    rfi_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # Submittals command
    sub_parser = subparsers.add_parser('submittals', help='List submittals')
    sub_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export project data')
    export_parser.add_argument('--project-id', required=True, help='Project ID')
    export_parser.add_argument('--output-dir', default='procore_export', help='Output directory')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    client = ProcorePAT()
    
    if args.command == 'setup':
        client.setup_token()
    elif args.command == 'me':
        client.get_me()
    elif args.command == 'companies':
        client.list_companies()
    elif args.command == 'projects':
        client.list_projects(args.company_id)
    elif args.command == 'rfis':
        client.list_rfis(args.project_id)
    elif args.command == 'submittals':
        client.list_submittals(args.project_id)
    elif args.command == 'export':
        client.export_project(args.project_id, args.output_dir)
    else:
        if not client.access_token:
            print("❌ No token configured. Run: ./procore-pat.py setup")


if __name__ == '__main__':
    main()