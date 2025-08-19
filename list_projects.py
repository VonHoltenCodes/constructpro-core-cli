#!/usr/bin/env python3
"""
List all projects for a Procore company
"""

import sys
import json
from pathlib import Path
import importlib.util

# Import the procore CLI module
spec = importlib.util.spec_from_file_location("procore_cli", str(Path(__file__).parent / 'src' / 'procore-cli.py'))
procore_cli_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(procore_cli_module)
ProcoreCLI = procore_cli_module.ProcoreCLI

def main():
    # Initialize CLI
    cli = ProcoreCLI()
    
    # Check authentication
    if not cli.check_auth():
        print("Error: Not authenticated. Please run './procore-cli auth' first")
        return
    
    print("✅ Authentication verified\n")
    
    # List all projects for your company
    company_id = input("Enter your Procore Company ID: ")
    print(f"=== Projects for Company ID: {company_id} ===\n")
    
    response = cli.api_request('GET', f'rest/v1.0/companies/{company_id}/projects')
    if response and response.status_code == 200:
        projects = response.json()
        print(f"Found {len(projects)} projects:\n")
        
        # Sort by project number if available
        projects.sort(key=lambda p: p.get('project_number', '') or p.get('name', ''))
        
        for project in projects:
            print(f"{'='*60}")
            print(f"Project ID: {project.get('id')}")
            print(f"Project Number: {project.get('project_number', 'N/A')}")
            print(f"Name: {project.get('name')}")
            print(f"Status: {project.get('status', 'N/A')}")
            print(f"Start Date: {project.get('start_date', 'N/A')}")
            print(f"End Date: {project.get('end_date', 'N/A')}")
            print(f"Stage: {project.get('stage', 'N/A')}")
            
            # Check if project number matches what we're looking for
            if str(project.get('project_number', '')).startswith('2025'):
                print("⭐ This might be the project you're looking for!")
        
        print(f"\n{'='*60}")
        print(f"Total: {len(projects)} projects")
        
        # Optionally search for specific project numbers
        search = input("\nSearch for project number prefix (or press Enter to skip): ")
        if search:
            matching_projects = [p for p in projects if str(p.get('project_number', '')).startswith(search)]
            if matching_projects:
                print(f"\n🎯 Found {len(matching_projects)} project(s) with number starting with '{search}':")
                for p in matching_projects:
                    print(f"   - ID: {p.get('id')}, Number: {p.get('project_number')}, Name: {p.get('name')}")
            else:
                print(f"\n⚠️  No projects found with number starting with '{search}'")
    else:
        print(f"Error fetching projects: {response.text if response else 'No response'}")

if __name__ == "__main__":
    main()