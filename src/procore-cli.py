#!/usr/bin/env python3
"""
Procore CLI - Bridge between Procore API and Claude Code
Enables AI-powered construction project management from Linux
"""

import os
import sys
import json
import argparse
import requests
from datetime import datetime, timedelta
from pathlib import Path
import configparser

class ProcoreCLI:
    """Main CLI wrapper for Procore API"""
    
    def __init__(self, config_path="~/.procore/config.ini"):
        self.config_path = Path(config_path).expanduser()
        self.config = self.load_config()
        self.session = requests.Session()
        self.access_token = None
        self.token_expiry = None
        
    def load_config(self):
        """Load configuration from file"""
        config = configparser.ConfigParser()
        if self.config_path.exists():
            config.read(self.config_path)
        return config
    
    def save_config(self):
        """Save configuration to file"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            self.config.write(f)
        os.chmod(self.config_path, 0o600)  # Secure the config file
    
    def setup(self):
        """Interactive setup for API credentials"""
        print("Procore CLI Setup")
        print("-" * 40)
        
        client_id = input("Enter Procore Client ID: ")
        client_secret = input("Enter Procore Client Secret: ")
        redirect_uri = input("Enter Redirect URI [http://localhost:8080]: ") or "http://localhost:8080"
        
        # For production use
        base_url = "https://api.procore.com"
        auth_url = "https://login.procore.com"
        
        use_sandbox = input("Use sandbox environment? (y/n) [n]: ").lower() == 'y'
        if use_sandbox:
            base_url = "https://sandbox.procore.com"
            auth_url = "https://login-sandbox.procore.com"
        
        if 'auth' not in self.config:
            self.config['auth'] = {}
        
        self.config['auth']['client_id'] = client_id
        self.config['auth']['client_secret'] = client_secret
        self.config['auth']['redirect_uri'] = redirect_uri
        self.config['auth']['base_url'] = base_url
        self.config['auth']['auth_url'] = auth_url
        
        self.save_config()
        print(f"\nConfiguration saved to {self.config_path}")
        print("\nNext step: Run 'procore-cli auth' to authenticate")
    
    def authenticate(self):
        """Get initial access token via OAuth2 flow"""
        if 'auth' not in self.config:
            print("Please run 'procore-cli setup' first")
            return False
        
        auth_url = self.config['auth']['auth_url']
        client_id = self.config['auth']['client_id']
        redirect_uri = self.config['auth']['redirect_uri']
        
        # Build authorization URL
        auth_endpoint = f"{auth_url}/oauth/authorize"
        params = {
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code'
        }
        
        auth_full_url = f"{auth_endpoint}?{'&'.join([f'{k}={v}' for k,v in params.items()])}"
        
        print("\nOpen this URL in your browser to authorize:")
        print(auth_full_url)
        print("\nAfter authorizing, you'll be redirected to a URL like:")
        print(f"{redirect_uri}?code=AUTHORIZATION_CODE")
        
        auth_code = input("\nEnter the authorization code from the URL: ")
        
        # Exchange code for tokens
        token_url = f"{auth_url}/oauth/token"
        data = {
            'grant_type': 'authorization_code',
            'code': auth_code,
            'client_id': client_id,
            'client_secret': self.config['auth']['client_secret'],
            'redirect_uri': redirect_uri
        }
        
        response = requests.post(token_url, data=data)
        if response.status_code == 200:
            tokens = response.json()
            self.config['auth']['refresh_token'] = tokens['refresh_token']
            self.save_config()
            print("\n✓ Authentication successful!")
            return True
        else:
            print(f"\n✗ Authentication failed: {response.text}")
            return False
    
    def check_auth(self):
        """Check if authentication is configured"""
        if 'auth' not in self.config:
            return False
        if 'refresh_token' not in self.config['auth']:
            return False
        # Try to refresh token to verify auth is working
        return self.refresh_access_token()
    
    def refresh_access_token(self):
        """Refresh the access token using refresh token"""
        if 'auth' not in self.config or 'refresh_token' not in self.config['auth']:
            print("No refresh token found. Please run 'procore-cli auth' first")
            return False
        
        token_url = f"{self.config['auth']['auth_url']}/oauth/token"
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.config['auth']['refresh_token'],
            'client_id': self.config['auth']['client_id'],
            'client_secret': self.config['auth']['client_secret']
        }
        
        response = requests.post(token_url, data=data)
        if response.status_code == 200:
            tokens = response.json()
            self.access_token = tokens['access_token']
            self.token_expiry = datetime.now() + timedelta(seconds=tokens.get('expires_in', 7200))
            if 'refresh_token' in tokens:
                self.config['auth']['refresh_token'] = tokens['refresh_token']
                self.save_config()
            return True
        return False
    
    def api_request(self, method, endpoint, **kwargs):
        """Make authenticated API request"""
        # Check and refresh token if needed
        if not self.access_token or datetime.now() >= self.token_expiry:
            if not self.refresh_access_token():
                return None
        
        url = f"{self.config['auth']['base_url']}/{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        response = self.session.request(method, url, headers=headers, **kwargs)
        
        if response.status_code == 401:  # Token expired
            if self.refresh_access_token():
                headers['Authorization'] = f'Bearer {self.access_token}'
                response = self.session.request(method, url, headers=headers, **kwargs)
        
        return response
    
    # ========== Company & Project Commands ==========
    
    def list_companies(self):
        """List all companies"""
        response = self.api_request('GET', 'rest/v1.0/companies')
        if response and response.status_code == 200:
            companies = response.json()
            for company in companies:
                print(f"ID: {company['id']}")
                print(f"Name: {company['name']}")
                print(f"Active: {company.get('is_active', 'N/A')}")
                print("-" * 40)
        else:
            print(f"Error fetching companies: {response.text if response else 'No response'}")
    
    def list_projects(self, company_id):
        """List all projects for a company"""
        response = self.api_request('GET', f'rest/v1.0/companies/{company_id}/projects')
        if response and response.status_code == 200:
            projects = response.json()
            for project in projects:
                print(f"ID: {project['id']}")
                print(f"Name: {project['name']}")
                print(f"Number: {project.get('project_number', 'N/A')}")
                print(f"Status: {project.get('status', 'N/A')}")
                print(f"Start Date: {project.get('start_date', 'N/A')}")
                print(f"End Date: {project.get('end_date', 'N/A')}")
                print("-" * 40)
        else:
            print(f"Error fetching projects: {response.text if response else 'No response'}")
    
    # ========== Document Management Commands ==========
    
    def list_documents(self, project_id):
        """List documents in a project"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/documents')
        if response and response.status_code == 200:
            documents = response.json()
            for doc in documents:
                print(f"ID: {doc['id']}")
                print(f"Name: {doc.get('name', 'N/A')}")
                print(f"Description: {doc.get('description', 'N/A')}")
                print(f"Created: {doc.get('created_at', 'N/A')}")
                print(f"File Size: {doc.get('file_size', 'N/A')}")
                print("-" * 40)
            return documents
        else:
            print(f"Error fetching documents: {response.text if response else 'No response'}")
            return []
    
    def download_document(self, project_id, document_id, output_path=None):
        """Download a document from Procore"""
        # First get document info
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/documents/{document_id}')
        if not response or response.status_code != 200:
            print(f"Error fetching document info: {response.text if response else 'No response'}")
            return
        
        doc_info = response.json()
        file_name = doc_info.get('name', f'document_{document_id}')
        
        if not output_path:
            output_path = file_name
        
        # Download file
        download_url = doc_info.get('download_url')
        if download_url:
            response = requests.get(download_url)
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                print(f"✓ Downloaded: {output_path}")
                return output_path
            else:
                print(f"✗ Download failed: {response.status_code}")
        else:
            print("✗ No download URL available")
    
    def upload_document(self, project_id, file_path, folder_id=None, description=""):
        """Upload a document to Procore"""
        file_path = Path(file_path)
        if not file_path.exists():
            print(f"✗ File not found: {file_path}")
            return
        
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f)}
            data = {
                'document[description]': description,
                'document[name]': file_path.name
            }
            if folder_id:
                data['document[folder_id]'] = folder_id
            
            response = self.api_request('POST', f'rest/v1.0/projects/{project_id}/documents', 
                                       files=files, data=data)
            
            if response and response.status_code in [200, 201]:
                print(f"✓ Uploaded: {file_path.name}")
                return response.json()
            else:
                print(f"✗ Upload failed: {response.text if response else 'No response'}")
    
    # ========== RFI Commands ==========
    
    def list_rfis(self, project_id):
        """List all RFIs for a project"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/rfis')
        if response and response.status_code == 200:
            rfis = response.json()
            for rfi in rfis:
                print(f"ID: {rfi['id']}")
                print(f"Number: {rfi.get('number', 'N/A')}")
                print(f"Subject: {rfi.get('subject', 'N/A')}")
                print(f"Status: {rfi.get('status', 'N/A')}")
                print(f"Created: {rfi.get('created_at', 'N/A')}")
                print(f"Due Date: {rfi.get('due_date', 'N/A')}")
                print(f"Assignee: {rfi.get('assignee', {}).get('name', 'N/A')}")
                print("-" * 40)
            return rfis
        else:
            print(f"Error fetching RFIs: {response.text if response else 'No response'}")
            return []
    
    def get_rfi(self, project_id, rfi_id):
        """Get detailed RFI information"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/rfis/{rfi_id}')
        if response and response.status_code == 200:
            rfi = response.json()
            print(json.dumps(rfi, indent=2))
            return rfi
        else:
            print(f"Error fetching RFI: {response.text if response else 'No response'}")
            return None
    
    # ========== Submittal Commands ==========
    
    def list_submittals(self, project_id):
        """List all submittals for a project"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/submittals')
        if response and response.status_code == 200:
            submittals = response.json()
            for submittal in submittals:
                print(f"ID: {submittal['id']}")
                print(f"Number: {submittal.get('number', 'N/A')}")
                print(f"Title: {submittal.get('title', 'N/A')}")
                print(f"Status: {submittal.get('status', 'N/A')}")
                print(f"Type: {submittal.get('type', 'N/A')}")
                print(f"Submitted Date: {submittal.get('submitted_date', 'N/A')}")
                print("-" * 40)
            return submittals
        else:
            print(f"Error fetching submittals: {response.text if response else 'No response'}")
            return []
    
    # ========== Drawing Commands ==========
    
    def list_drawings(self, project_id):
        """List all drawings for a project"""
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}/drawings')
        if response and response.status_code == 200:
            drawings = response.json()
            for drawing in drawings:
                print(f"ID: {drawing['id']}")
                print(f"Number: {drawing.get('number', 'N/A')}")
                print(f"Title: {drawing.get('title', 'N/A')}")
                print(f"Revision: {drawing.get('revision', 'N/A')}")
                print(f"Discipline: {drawing.get('discipline', 'N/A')}")
                print("-" * 40)
            return drawings
        else:
            print(f"Error fetching drawings: {response.text if response else 'No response'}")
            return []
    
    # ========== Export Commands for Claude Analysis ==========
    
    def export_project_data(self, project_id, output_dir="procore_export"):
        """Export all project data for Claude Code analysis"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        print(f"Exporting project {project_id} to {output_path}")
        
        # Export project info
        response = self.api_request('GET', f'rest/v1.0/projects/{project_id}')
        if response and response.status_code == 200:
            with open(output_path / "project_info.json", 'w') as f:
                json.dump(response.json(), f, indent=2)
            print("✓ Exported project info")
        
        # Export RFIs
        rfis = self.list_rfis(project_id)
        if rfis:
            with open(output_path / "rfis.json", 'w') as f:
                json.dump(rfis, f, indent=2)
            print(f"✓ Exported {len(rfis)} RFIs")
        
        # Export Submittals
        submittals = self.list_submittals(project_id)
        if submittals:
            with open(output_path / "submittals.json", 'w') as f:
                json.dump(submittals, f, indent=2)
            print(f"✓ Exported {len(submittals)} submittals")
        
        # Export Drawings list
        drawings = self.list_drawings(project_id)
        if drawings:
            with open(output_path / "drawings.json", 'w') as f:
                json.dump(drawings, f, indent=2)
            print(f"✓ Exported {len(drawings)} drawings")
        
        # Export Documents list
        documents = self.list_documents(project_id)
        if documents:
            with open(output_path / "documents.json", 'w') as f:
                json.dump(documents, f, indent=2)
            print(f"✓ Exported {len(documents)} documents")
        
        print(f"\n✓ Export complete: {output_path}")
        print("\nYou can now use Claude Code to analyze these files!")
        return output_path


def main():
    parser = argparse.ArgumentParser(description='Procore CLI - Construction Management from Linux')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Setup command
    subparsers.add_parser('setup', help='Configure Procore API credentials')
    
    # Auth command
    subparsers.add_parser('auth', help='Authenticate with Procore')
    
    # Company commands
    subparsers.add_parser('companies', help='List all companies')
    
    # Project commands
    project_parser = subparsers.add_parser('projects', help='Project operations')
    project_parser.add_argument('--company-id', required=True, help='Company ID')
    
    # Document commands
    doc_parser = subparsers.add_parser('documents', help='Document operations')
    doc_parser.add_argument('--project-id', required=True, help='Project ID')
    doc_parser.add_argument('--download', metavar='DOC_ID', help='Download document by ID')
    doc_parser.add_argument('--upload', metavar='FILE_PATH', help='Upload document')
    doc_parser.add_argument('--output', help='Output path for download')
    
    # RFI commands
    rfi_parser = subparsers.add_parser('rfis', help='RFI operations')
    rfi_parser.add_argument('--project-id', required=True, help='Project ID')
    rfi_parser.add_argument('--get', metavar='RFI_ID', help='Get specific RFI details')
    
    # Submittal commands
    submittal_parser = subparsers.add_parser('submittals', help='Submittal operations')
    submittal_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # Drawing commands
    drawing_parser = subparsers.add_parser('drawings', help='Drawing operations')
    drawing_parser.add_argument('--project-id', required=True, help='Project ID')
    
    # Export command for Claude analysis
    export_parser = subparsers.add_parser('export', help='Export project data for Claude Code analysis')
    export_parser.add_argument('--project-id', required=True, help='Project ID')
    export_parser.add_argument('--output-dir', default='procore_export', help='Output directory')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = ProcoreCLI()
    
    if args.command == 'setup':
        cli.setup()
    elif args.command == 'auth':
        cli.authenticate()
    elif args.command == 'companies':
        cli.list_companies()
    elif args.command == 'projects':
        cli.list_projects(args.company_id)
    elif args.command == 'documents':
        if args.download:
            cli.download_document(args.project_id, args.download, args.output)
        elif args.upload:
            cli.upload_document(args.project_id, args.upload)
        else:
            cli.list_documents(args.project_id)
    elif args.command == 'rfis':
        if args.get:
            cli.get_rfi(args.project_id, args.get)
        else:
            cli.list_rfis(args.project_id)
    elif args.command == 'submittals':
        cli.list_submittals(args.project_id)
    elif args.command == 'drawings':
        cli.list_drawings(args.project_id)
    elif args.command == 'export':
        cli.export_project_data(args.project_id, args.output_dir)


if __name__ == '__main__':
    main()