#!/usr/bin/env python3
"""
Rename existing reports to follow new naming conventions
Creates proper directory structure and organizes files
"""

import os
import shutil
from datetime import datetime
from pathlib import Path

def create_directory_structure(base_path, project_id):
    """Create the standardized directory structure"""
    
    year = datetime.now().strftime('%Y')
    month = datetime.now().strftime('%m')
    
    directories = [
        f"{base_path}/project_{project_id}/{year}/{month}/daily",
        f"{base_path}/project_{project_id}/{year}/{month}/weekly",
        f"{base_path}/project_{project_id}/{year}/{month}/monthly",
        f"{base_path}/project_{project_id}/{year}/archives",
        f"{base_path}/project_{project_id}/latest",
        f"{base_path}/_templates",
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        
    print(f"✅ Created directory structure for project {project_id}")
    return f"{base_path}/project_{project_id}/{year}/{month}/daily"

def rename_legacy_reports(project_id, dry_run=False):
    """Rename existing reports to new naming convention"""
    
    timestamp = datetime.now().strftime('%Y%m%d')
    export_dir = Path(f'exports/project_{project_id}')
    
    if not export_dir.exists():
        print(f"❌ Directory {export_dir} does not exist")
        return
    
    # Define rename mappings
    renames = {
        'SUBMITTAL_LOG.md': f'submittal_log_{project_id}_{timestamp}_all.md',
        'RFI_LOG.md': f'rfi_log_{project_id}_{timestamp}_all.md',
        'VENDOR_COI_LOG.md': f'vendor_coi_{project_id}_{timestamp}_all.md',
        'PROJECT_HEALTH_REPORT.md': f'health_report_{project_id}_{timestamp}.md',
        'submittals.json': f'submittals_{project_id}_{timestamp}_000000.json',
        'rfis.json': f'rfis_{project_id}_{timestamp}_000000.json',
    }
    
    print(f"\n{'DRY RUN - ' if dry_run else ''}Renaming files for project {project_id}:")
    print("-" * 60)
    
    renamed_count = 0
    for old_name, new_name in renames.items():
        old_path = export_dir / old_name
        if old_path.exists():
            new_path = export_dir / new_name
            
            # Check if new file already exists
            if new_path.exists():
                # Add version number if file exists
                base, ext = os.path.splitext(new_name)
                version = 2
                while new_path.exists():
                    new_name = f"{base}_v{version}{ext}"
                    new_path = export_dir / new_name
                    version += 1
            
            if dry_run:
                print(f"  Would rename: {old_name}")
                print(f"           to: {new_name}")
            else:
                old_path.rename(new_path)
                print(f"  ✅ Renamed: {old_name}")
                print(f"         to: {new_name}")
                renamed_count += 1
        else:
            print(f"  ⏭️  Skipped: {old_name} (not found)")
    
    if not dry_run:
        print(f"\n✅ Renamed {renamed_count} files")
    
    return renamed_count

def organize_into_folders(project_id, dry_run=False):
    """Organize renamed files into proper directory structure"""
    
    export_dir = Path(f'exports/project_{project_id}')
    year = datetime.now().strftime('%Y')
    month = datetime.now().strftime('%m')
    daily_dir = export_dir / year / month / 'daily'
    
    if not export_dir.exists():
        return
    
    print(f"\n{'DRY RUN - ' if dry_run else ''}Organizing files into folders:")
    print("-" * 60)
    
    # Find all report files with new naming convention
    report_patterns = [
        'health_report_*.md',
        'submittal_log_*.md',
        'rfi_log_*.md',
        'vendor_coi_*.md',
        'submittals_*.json',
        'rfis_*.json',
    ]
    
    moved_count = 0
    for pattern in report_patterns:
        for file_path in export_dir.glob(pattern):
            if file_path.is_file():
                dest_path = daily_dir / file_path.name
                
                if dry_run:
                    print(f"  Would move: {file_path.name}")
                    print(f"         to: {daily_dir.relative_to(export_dir)}/")
                else:
                    # Create directory if it doesn't exist
                    daily_dir.mkdir(parents=True, exist_ok=True)
                    
                    # Move file
                    shutil.move(str(file_path), str(dest_path))
                    print(f"  ✅ Moved: {file_path.name}")
                    print(f"       to: {daily_dir.relative_to(export_dir)}/")
                    moved_count += 1
    
    if not dry_run:
        print(f"\n✅ Moved {moved_count} files to organized structure")
    
    return moved_count

def create_latest_symlinks(project_id):
    """Create symlinks to latest versions of each report type"""
    
    export_dir = Path(f'exports/project_{project_id}')
    year = datetime.now().strftime('%Y')
    month = datetime.now().strftime('%m')
    daily_dir = export_dir / year / month / 'daily'
    latest_dir = export_dir / 'latest'
    
    if not daily_dir.exists():
        print(f"❌ Daily directory does not exist: {daily_dir}")
        return
    
    latest_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nCreating latest symlinks:")
    print("-" * 60)
    
    # Report types to link
    report_types = {
        'health_report': 'latest_health_report.md',
        'submittal_log': 'latest_submittal_log.md',
        'rfi_log': 'latest_rfi_log.md',
        'vendor_coi': 'latest_vendor_coi.md',
    }
    
    for report_prefix, link_name in report_types.items():
        # Find the most recent file of this type
        files = sorted(daily_dir.glob(f'{report_prefix}_{project_id}_*.md'), reverse=True)
        
        if files:
            most_recent = files[0]
            link_path = latest_dir / link_name
            
            # Remove existing symlink if it exists
            if link_path.exists() or link_path.is_symlink():
                link_path.unlink()
            
            # Create relative symlink
            relative_path = os.path.relpath(most_recent, latest_dir)
            link_path.symlink_to(relative_path)
            print(f"  ✅ Created symlink: {link_name}")
            print(f"                  -> {most_recent.name}")

def generate_index_file(project_id):
    """Generate an index file listing all reports"""
    
    export_dir = Path(f'exports/project_{project_id}')
    year = datetime.now().strftime('%Y')
    month = datetime.now().strftime('%m')
    daily_dir = export_dir / year / month / 'daily'
    
    if not daily_dir.exists():
        return
    
    index_content = f"""# 📁 Project {project_id} - Report Index
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📋 Latest Reports

### Health Reports
"""
    
    # List all health reports
    for report in sorted(daily_dir.glob('health_report_*.md'), reverse=True)[:5]:
        index_content += f"- [{report.name}]({report.relative_to(export_dir)})\n"
    
    index_content += "\n### Submittal Logs\n"
    for report in sorted(daily_dir.glob('submittal_log_*.md'), reverse=True)[:5]:
        index_content += f"- [{report.name}]({report.relative_to(export_dir)})\n"
    
    index_content += "\n### RFI Logs\n"
    for report in sorted(daily_dir.glob('rfi_log_*.md'), reverse=True)[:5]:
        index_content += f"- [{report.name}]({report.relative_to(export_dir)})\n"
    
    index_content += "\n### Vendor COI Logs\n"
    for report in sorted(daily_dir.glob('vendor_coi_*.md'), reverse=True)[:5]:
        index_content += f"- [{report.name}]({report.relative_to(export_dir)})\n"
    
    index_content += "\n## 📊 Statistics\n"
    
    # Count files
    total_reports = len(list(daily_dir.glob('*.md')))
    total_data = len(list(daily_dir.glob('*.json')))
    
    index_content += f"""
- Total Report Files: {total_reports}
- Total Data Files: {total_data}
- Storage Location: `{daily_dir}`

## 🔗 Quick Links

- [Latest Health Report](latest/latest_health_report.md)
- [Latest Submittal Log](latest/latest_submittal_log.md)
- [Latest RFI Log](latest/latest_rfi_log.md)
- [Latest Vendor COI Log](latest/latest_vendor_coi.md)

---
*Use the [File Naming Conventions](../../FILE_NAMING_CONVENTIONS.md) guide for reference*
"""
    
    index_path = export_dir / 'INDEX.md'
    with open(index_path, 'w') as f:
        f.write(index_content)
    
    print(f"\n✅ Generated index file: {index_path}")

def main():
    """Main execution function"""
    
    print("=" * 60)
    print("REPORT FILE REORGANIZATION TOOL")
    print("=" * 60)
    
    project_id = input("\nEnter Project ID to reorganize: ")
    
    # Ask for confirmation
    response = input(f"Reorganize reports for project {project_id}? (y/n/dry-run): ").lower()
    
    if response == 'dry-run':
        print("\n🔍 DRY RUN MODE - No changes will be made")
        rename_legacy_reports(project_id, dry_run=True)
        organize_into_folders(project_id, dry_run=True)
    elif response == 'y':
        print("\n🚀 Starting file reorganization...")
        
        # Step 1: Create directory structure
        daily_dir = create_directory_structure('exports', project_id)
        
        # Step 2: Rename files
        renamed = rename_legacy_reports(project_id, dry_run=False)
        
        # Step 3: Organize into folders
        if renamed > 0:
            moved = organize_into_folders(project_id, dry_run=False)
            
            # Step 4: Create latest symlinks
            if moved > 0:
                create_latest_symlinks(project_id)
                
                # Step 5: Generate index
                generate_index_file(project_id)
        
        print("\n" + "=" * 60)
        print("✅ REORGANIZATION COMPLETE")
        print("=" * 60)
        print(f"\nReports are now organized in:")
        print(f"  exports/project_{project_id}/{datetime.now().strftime('%Y/%m')}/daily/")
        print(f"\nLatest reports available in:")
        print(f"  exports/project_{project_id}/latest/")
        print(f"\nView the index at:")
        print(f"  exports/project_{project_id}/INDEX.md")
    else:
        print("❌ Operation cancelled")

if __name__ == "__main__":
    main()