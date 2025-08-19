# 📁 File Naming Conventions & Directory Structure
**ConstructPro Core CLI - File Management System**  
**Version:** 1.0  
**Last Updated:** August 2025

---

## 🎯 Purpose

This document establishes standardized file naming conventions for all project reports, logs, and exports to:
- Prevent file overwrites and version conflicts
- Enable easy sorting and searching
- Maintain clear audit trails
- Support automated archiving and retrieval

---

## 📋 General Naming Rules

### Core Principles
1. **NO SPACES** - Use underscores `_` or hyphens `-`
2. **LOWERCASE** - Keep all filenames lowercase (except for README files)
3. **TIMESTAMPS** - Include dates in ISO format `YYYYMMDD`
4. **VERSION NUMBERS** - Use semantic versioning when applicable `v1.0.0`
5. **DESCRIPTIVE** - Names should be self-documenting

### Date Format Standards
- **Daily Reports:** `YYYYMMDD` (20250819)
- **Monthly Reports:** `YYYYMM` (202508)
- **Timestamped Files:** `YYYYMMDD_HHMMSS` (20250819_143025)
- **Date Ranges:** `YYYYMMDD-YYYYMMDD` (20250801-20250831)

---

## 📂 Directory Structure

```
constructpro-lo-destro/
├── exports/
│   ├── project_{project_id}/
│   │   ├── {YYYY}/                     # Year folder
│   │   │   ├── {MM}/                   # Month folder
│   │   │   │   ├── daily/              # Daily reports
│   │   │   │   ├── weekly/             # Weekly summaries
│   │   │   │   └── monthly/            # Monthly summaries
│   │   │   └── archives/               # Compressed old reports
│   │   └── latest/                     # Symlinks to most recent files
│   └── _templates/                     # Report templates
├── logs/
│   ├── system/                         # System operation logs
│   ├── api/                            # API call logs
│   └── errors/                         # Error logs
└── reports/
    ├── health/                         # Health reports
    ├── submittals/                     # Submittal logs
    ├── rfis/                           # RFI logs
    └── vendor_coi/                     # Vendor COI logs
```

---

## 📝 File Naming Patterns

### 1. Health Reports
```
health_report_{project_id}_{YYYYMMDD}.md
health_report_{project_id}_{YYYYMMDD}_v{version}.md

Examples:
health_report_PROJECT123_20250819.md
health_report_PROJECT123_20250819_v2.md
```

### 2. Submittal Logs
```
submittal_log_{project_id}_{YYYYMMDD}_{status}.md

Status options: all, open, closed, pending

Examples:
submittal_log_PROJECT123_20250819_all.md
submittal_log_PROJECT123_20250819_open.md
```

### 3. RFI Logs
```
rfi_log_{project_id}_{YYYYMMDD}_{status}.md

Status options: all, open, closed, critical

Examples:
rfi_log_PROJECT123_20250819_all.md
rfi_log_PROJECT123_20250819_critical.md
```

### 4. Vendor COI Logs
```
vendor_coi_{project_id}_{YYYYMMDD}_{status}.md

Status options: all, expired, current, expiring

Examples:
vendor_coi_PROJECT123_20250819_all.md
vendor_coi_PROJECT123_20250819_expired.md
```

### 5. Raw Data Exports (JSON)
```
{datatype}_{project_id}_{YYYYMMDD}_{HHMMSS}.json

Examples:
submittals_PROJECT123_20250819_143025.json
rfis_PROJECT123_20250819_143025.json
vendors_PROJECT123_20250819_143025.json
```

### 6. System Logs
```
{operation}_{YYYYMMDD}_{HHMMSS}.log

Examples:
api_calls_20250819_143025.log
sync_operation_20250819_143025.log
error_20250819_143025.log
```

### 7. Comparison/Diff Reports
```
{report_type}_compare_{project_id}_{YYYYMMDD}_vs_{YYYYMMDD}.md

Examples:
health_compare_PROJECT123_20250812_vs_20250819.md
submittal_compare_PROJECT123_20250801_vs_20250831.md
```

### 8. Consolidated Reports
```
consolidated_{report_type}_{project_id}_{period}_{YYYYMMDD}.md

Period options: daily, weekly, monthly, quarterly

Examples:
consolidated_health_PROJECT123_weekly_20250819.md
consolidated_submittals_PROJECT123_monthly_20250831.md
```

---

## 🔄 Versioning Strategy

### When to Version
- **Major Changes:** Significant report format changes (v2.0.0)
- **Minor Updates:** Additional data fields or sections (v1.1.0)
- **Corrections:** Error fixes or data corrections (v1.0.1)

### Version Tracking
```
# In report header
Report Version: 1.2.0
Generated: 2025-08-19 14:30:25
Previous Version: 1.1.0 (2025-08-18)
```

---

## 🗄️ Archival Rules

### Active Files (< 30 days)
- Keep in main project directory
- Use latest/ symlinks for current reports

### Archive Files (30-90 days)
- Move to monthly folders
- Compress large JSON files

### Historical Files (> 90 days)
- Compress into quarterly archives
- Name: `archive_{project_id}_Q{quarter}_{YYYY}.tar.gz`

---

## 💻 Implementation Scripts

### Rename Existing Files Script
```python
#!/usr/bin/env python3
# rename_reports.py
import os
from datetime import datetime
from pathlib import Path

def rename_legacy_reports(project_id):
    """Rename existing reports to new convention"""
    timestamp = datetime.now().strftime('%Y%m%d')
    
    renames = {
        'SUBMITTAL_LOG.md': f'submittal_log_{project_id}_{timestamp}_all.md',
        'RFI_LOG.md': f'rfi_log_{project_id}_{timestamp}_all.md',
        'VENDOR_COI_LOG.md': f'vendor_coi_{project_id}_{timestamp}_all.md',
        'PROJECT_HEALTH_REPORT.md': f'health_report_{project_id}_{timestamp}.md',
    }
    
    export_dir = Path(f'exports/project_{project_id}')
    for old_name, new_name in renames.items():
        old_path = export_dir / old_name
        if old_path.exists():
            new_path = export_dir / new_name
            old_path.rename(new_path)
            print(f'Renamed: {old_name} -> {new_name}')
```

### Auto-Archive Script
```bash
#!/bin/bash
# archive_old_reports.sh

# Archive reports older than 90 days
find exports/ -name "*.md" -mtime +90 -exec gzip {} \;

# Move 30-day old reports to monthly folders
find exports/ -name "*_202507*.md" -exec mv {} exports/archives/2025/07/ \;
```

---

## 📊 Benefits of This System

1. **Searchability:** Easy to find reports by date, type, or project
2. **Sortability:** Files naturally sort chronologically
3. **Automation:** Scripts can easily parse standardized names
4. **Audit Trail:** Clear history of all generated reports
5. **No Overwrites:** Timestamps prevent accidental data loss
6. **Scalability:** Works for single project or thousands

---

## 🚀 Migration Plan

### Phase 1: Immediate (Today)
1. Update all report generators to use new naming
2. Create directory structure
3. Rename existing reports

### Phase 2: This Week
1. Implement auto-archival scripts
2. Set up latest/ symlinks
3. Create cleanup routines

### Phase 3: This Month
1. Add report comparison tools
2. Implement search functionality
3. Create dashboard for report management

---

## 📝 Quick Reference Card

```
Report Type          | Pattern                                    | Example
---------------------|--------------------------------------------|---------------------------------
Health Report        | health_report_{pid}_{date}.md             | health_report_PROJECT123_20250819.md
Submittal Log        | submittal_log_{pid}_{date}_{status}.md    | submittal_log_PROJECT123_20250819_open.md
RFI Log              | rfi_log_{pid}_{date}_{status}.md          | rfi_log_PROJECT123_20250819_all.md
Vendor COI           | vendor_coi_{pid}_{date}_{status}.md       | vendor_coi_PROJECT123_20250819_expired.md
Raw Data             | {type}_{pid}_{date}_{time}.json           | rfis_PROJECT123_20250819_143025.json
System Log           | {op}_{date}_{time}.log                    | api_calls_20250819_143025.log
Comparison           | {type}_compare_{pid}_{date1}_vs_{date2}.md| health_compare_PROJECT123_20250812_vs_20250819.md
Archive              | archive_{pid}_Q{q}_{year}.tar.gz          | archive_PROJECT123_Q3_2025.tar.gz
```

---

## 🔧 Configuration File

Create `.naming_config.json` in project root:

```json
{
  "date_format": "YYYYMMDD",
  "time_format": "HHMMSS",
  "separator": "_",
  "lowercase": true,
  "auto_archive_days": 90,
  "compress_after_days": 30,
  "report_retention_days": 365,
  "enable_versioning": true,
  "create_latest_symlinks": true
}
```

---

## 📚 Examples of Good vs Bad Naming

### ❌ BAD - Avoid These
```
Project Health Report.md          # Spaces in filename
HEALTH-REPORT-FINAL.md           # All caps, no date
health_report_new.md             # No project ID or date
report_v2_final_FINAL.md         # Unclear versioning
Aug19_HealthReport.md            # Non-standard date format
```

### ✅ GOOD - Follow These
```
health_report_PROJECT123_20250819.md
submittal_log_PROJECT123_20250819_open.md
vendor_coi_PROJECT123_20250819_expired.md
rfis_PROJECT123_20250819_143025.json
consolidated_health_PROJECT123_weekly_20250819.md
```

---

## 🤝 Team Agreement

All team members and automated systems must follow these conventions:
- [ ] Development team
- [ ] API integrations
- [ ] Report generators
- [ ] Archive scripts
- [ ] Backup systems

---

*Document Version: 1.0.0*  
*Effective Date: August 19, 2025*  
*Next Review: September 19, 2025*