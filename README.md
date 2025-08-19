# ConstructPro Core CLI

```
 ██████╗ ██████╗ ███╗   ██╗███████╗████████╗██████╗ ██╗   ██╗ ██████╗████████╗
██╔════╝██╔═══██╗████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██║   ██║██╔════╝╚══██╔══╝
██║     ██║   ██║██╔██╗ ██║███████╗   ██║   ██████╔╝██║   ██║██║        ██║   
██║     ██║   ██║██║╚██╗██║╚════██║   ██║   ██╔══██╗██║   ██║██║        ██║   
╚██████╗╚██████╔╝██║ ╚████║███████║   ██║   ██║  ██║╚██████╔╝╚██████╗   ██║   
 ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝  ╚═════╝   ╚═╝   

        ██████╗ ██████╗  ██████╗      ██████╗██╗     ██╗
        ██╔══██╗██╔══██╗██╔═══██╗    ██╔════╝██║     ██║
        ██████╔╝██████╔╝██║   ██║    ██║     ██║     ██║
        ██╔═══╝ ██╔══██╗██║   ██║    ██║     ██║     ██║
        ██║     ██║  ██║╚██████╔╝    ╚██████╗███████╗██║
        ╚═╝     ╚═╝  ╚═╝ ╚═════╝      ╚═════╝╚══════╝╚═╝
                                                     
              🏗️  CLAUDE CODE + PROCORE = AI CONSTRUCTION  🏗️
```

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Procore API](https://img.shields.io/badge/Procore-API-orange.svg)](https://developers.procore.com/)
[![Claude Code](https://img.shields.io/badge/Claude_Code-Ready-purple.svg)](https://claude.ai/code)

## 🚀 Overview

**ConstructPro Core CLI** bridges Procore's construction management platform with Claude Code's AI capabilities. Built specifically for Claude Code CLI users who want to leverage AI for construction project management, data analysis, and automated reporting.

### ⚡ Built for Claude Code CLI

This tool is designed to work seamlessly with Claude Code's command-line interface:
- Export Procore data directly to Claude-readable formats
- Generate reports optimized for Claude's analysis
- Structured prompts for construction-specific insights
- Automated file organization for AI workflows

### 🎯 Key Features

- **🔐 OAuth2 Authentication** - Secure Procore API connection
- **📋 Document Management** - Track reviews and approvals
- **❓ RFI Intelligence** - AI-powered response analysis
- **📝 Submittal Workflows** - Automated status tracking
- **💰 Change Order Insights** - Financial impact analysis
- **🏥 Health Reports** - Claude-generated recommendations
- **📊 Smart Exports** - Claude-optimized JSON formatting
- **🗂️ Version Control** - Timestamped report management

## 🏗️ Why ConstructPro + Claude Code?

Construction generates massive data. Claude Code makes it intelligent:
- **Natural Language Queries**: Ask Claude about your project data
- **Pattern Recognition**: AI identifies trends humans might miss
- **Automated Analysis**: Let Claude review hundreds of RFIs instantly
- **Smart Recommendations**: Get AI-powered improvement suggestions
- **Report Generation**: Claude creates professional documentation

## 📦 Installation

### Prerequisites

- Python 3.8+
- [Procore Developer Account](https://developers.procore.com/)
- [Claude Code CLI](https://claude.ai/code) (for AI features)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/VonHoltenCodes/constructpro-core-cli.git
   cd constructpro-core-cli
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Procore API**
   ```bash
   python scripts/procore-setup.py
   ```

4. **Authenticate**
   ```bash
   python src/procore-cli.py auth
   ```

## 🔧 Configuration

### Procore API Setup

1. **Create Procore App**
   - Visit [Procore Developers](https://developers.procore.com/)
   - Create new application
   - Copy Client ID and Secret

2. **Configure CLI**
   ```bash
   # Interactive setup
   python scripts/procore-setup.py
   
   # Or use environment variables
   export PROCORE_CLIENT_ID=your_client_id
   export PROCORE_CLIENT_SECRET=your_secret
   ```

### Example Configuration

Create `config.ini` from template:
```ini
[auth]
client_id = YOUR_CLIENT_ID_HERE
client_secret = YOUR_CLIENT_SECRET_HERE
redirect_uri = http://localhost:8080
base_url = https://api.procore.com
auth_url = https://login.procore.com
```

## 📖 Usage with Claude Code

### Basic Workflow

1. **Export Project Data**
   ```bash
   python src/procore-cli.py export --project-id PROJECT_ID
   ```

2. **Open in Claude Code**
   ```bash
   # Claude Code will automatically read the exported JSON
   claude-code exports/project_*/latest/
   ```

3. **Example Claude Prompts**
   ```
   "Analyze the RFI response times and identify which subcontractors are causing delays"
   
   "Review all change orders and calculate cumulative budget impact by trade"
   
   "Generate a project health report highlighting critical issues"
   
   "Check submittal rejections and identify common problems"
   ```

### Command Examples

```bash
# List companies
python src/procore-cli.py companies

# List projects
python src/procore-cli.py projects --company-id COMPANY_ID

# Generate health report
python generate_health_report.py --project-id PROJECT_ID

# Export for Claude analysis
python src/procore-cli.py export --project-id PROJECT_ID --format claude
```

## 🤖 Claude Code Integration

### Optimized Data Export

The CLI exports data in Claude-friendly formats:
```json
{
  "project_metadata": {
    "id": "PROJECT_ID",
    "name": "Project Name",
    "export_date": "2024-01-15"
  },
  "rfis": [...],
  "submittals": [...],
  "change_orders": [...]
}
```

### Analysis Templates

Pre-built prompts for common analyses:
- RFI Response Time Analysis
- Submittal Approval Bottlenecks
- Change Order Trend Analysis
- Vendor Performance Review
- Schedule Impact Assessment

## 📊 Report Structure

```
exports/
├── project_12345/
│   ├── 2024/01/daily/
│   │   ├── health_report_12345_20240115.md
│   │   ├── submittal_log_12345_20240115_all.md
│   │   └── rfi_log_12345_20240115_open.md
│   └── latest/  # Claude Code reads from here
│       ├── project_data.json
│       └── analysis_ready.json
```

## 🛠️ Development

### Project Structure
```
constructpro-core-cli/
├── src/                    # Core CLI code
│   ├── procore-cli.py     # Main CLI
│   ├── procore-commercial.py  # Commercial features
│   └── procore-pat.py     # PAT authentication
├── scripts/               # Setup utilities
├── templates/            # Report templates
├── exports/             # Generated data
└── tests/              # Test suite
```

### Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 🔒 Security

- Credentials stored in `~/.procore/`
- Never commit API keys
- Use `.env` for local development
- See [SECURITY.md](SECURITY.md) for details

## 📝 File Naming Convention

Timestamped, versioned reports:
- `health_report_{project}_{YYYYMMDD}.md`
- `rfi_log_{project}_{YYYYMMDD}_{status}.md`
- `submittal_log_{project}_{YYYYMMDD}_{status}.md`

Details in [FILE_NAMING_CONVENTIONS.md](FILE_NAMING_CONVENTIONS.md)

## 🤝 Support & Community

- **Issues**: [GitHub Issues](https://github.com/VonHoltenCodes/constructpro-core-cli/issues)
- **Discussions**: [GitHub Discussions](https://github.com/VonHoltenCodes/constructpro-core-cli/discussions)
- **Wiki**: [Project Wiki](https://github.com/VonHoltenCodes/constructpro-core-cli/wiki)

## 📜 License

MIT License - see [LICENSE](LICENSE)

## 🙏 Acknowledgments

- Built for construction professionals using Claude Code CLI
- Powered by [Procore API](https://developers.procore.com/)
- AI by [Claude (Anthropic)](https://claude.ai/)

## 🚧 Roadmap

- [ ] Real-time Claude analysis
- [ ] Automated daily reports
- [ ] Multi-project dashboards
- [ ] Slack/Teams integration
- [ ] Predictive analytics
- [ ] Mobile companion app

---

**Made with 🧡 for Construction + Claude Code Community**

**A [VonHoltenCodes](https://github.com/VonHoltenCodes) Project**