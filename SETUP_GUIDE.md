# Setup Guide - ConstructPro Core CLI

This guide will walk you through setting up the ConstructPro Core CLI with your Procore account.

## Prerequisites

- Python 3.8 or higher
- Procore account with API access
- Claude Code CLI (optional, for AI features)

## Step 1: Create a Procore Developer Account

1. Go to [https://developers.procore.com/](https://developers.procore.com/)
2. Click "Sign Up" if you don't have an account
3. Log in with your Procore credentials

## Step 2: Create a New App

1. In the Procore Developer Portal, click "Create App"
2. Fill in the application details:
   - **App Name**: ConstructPro Core CLI
   - **Description**: CLI tool for Procore + Claude Code integration
   - **App Type**: Select "Server-side"
   - **Redirect URI**: `http://localhost:8080/callback`

3. After creating the app, you'll receive:
   - **Client ID** (looks like: `abc123def456...`)
   - **Client Secret** (keep this secure!)

## Step 3: Clone and Install

```bash
# Clone the repository
git clone https://github.com/VonHoltenCodes/constructpro-core-cli.git
cd constructpro-core-cli

# Install Python dependencies
pip install -r requirements.txt
```

## Step 4: Configure Your Credentials

### Option A: Interactive Setup (Recommended)

Run the setup script:
```bash
python scripts/procore-setup.py
```

You'll be prompted for:
- Client ID (from Step 2)
- Client Secret (from Step 2)
- Redirect URI (default: http://localhost:8080/callback)
- Environment (production or sandbox)

### Option B: Manual Configuration

1. Copy the example configuration:
```bash
cp config/config.example.ini config/config.ini
```

2. Edit `config/config.ini`:
```ini
[auth]
client_id = YOUR_CLIENT_ID_HERE
client_secret = YOUR_CLIENT_SECRET_HERE
redirect_uri = http://localhost:8080/callback
base_url = https://api.procore.com
auth_url = https://login.procore.com
```

### Option C: Environment Variables

Create a `.env` file:
```bash
cp .env.example .env
```

Edit `.env`:
```env
PROCORE_CLIENT_ID=your_client_id_here
PROCORE_CLIENT_SECRET=your_client_secret_here
PROCORE_REDIRECT_URI=http://localhost:8080/callback
PROCORE_ENVIRONMENT=production
```

## Step 5: Authenticate with Procore

Run the authentication command:
```bash
python src/procore-cli.py auth
```

This will:
1. Open your browser to the Procore login page
2. After login, redirect to `http://localhost:8080/callback?code=AUTH_CODE`
3. Copy the `AUTH_CODE` from the URL
4. Paste it when prompted in the terminal

## Step 6: Verify Your Setup

Test the connection:
```bash
# List your companies
python src/procore-cli.py companies

# If successful, you'll see your company listed
```

## Step 7: Find Your Company ID

From the companies list, note your Company ID. You'll need this for all operations:
```bash
# List projects for your company
python src/procore-cli.py projects --company-id YOUR_COMPANY_ID
```

## Troubleshooting

### "Authentication failed" error
- Verify your Client ID and Secret are correct
- Check that your redirect URI matches exactly
- Ensure your app is activated in Procore Developer Portal

### "No companies found" error
- Verify your Procore user has API access permissions
- Check that your app has the correct OAuth scopes

### "Connection refused" error
- Check your internet connection
- Verify the base_url is correct (production vs sandbox)

## Using Sandbox Environment

For testing without affecting production data:

1. Create a sandbox account at [sandbox.procore.com](https://sandbox.procore.com)
2. Create a sandbox app in the developer portal
3. Configure with sandbox URLs:
```ini
[auth]
base_url = https://sandbox.procore.com
auth_url = https://login-sandbox.procore.com
```

## Next Steps

Now that you're connected, try:

1. **List Projects**
   ```bash
   python list_projects.py
   ```

2. **Generate Health Report**
   ```bash
   python generate_health_report.py --project-id PROJECT_ID
   ```

3. **Export for Claude Analysis**
   ```bash
   python src/procore-cli.py export --project-id PROJECT_ID
   ```

## Security Best Practices

1. **Never commit credentials** to version control
2. **Use environment variables** for production
3. **Rotate API keys** regularly
4. **Limit OAuth scopes** to what you need
5. **Use sandbox** for development/testing

## Getting Help

- **Documentation**: See the [docs/](docs/) folder
- **Issues**: [GitHub Issues](https://github.com/VonHoltenCodes/constructpro-core-cli/issues)
- **Procore API Docs**: [developers.procore.com/reference](https://developers.procore.com/reference)

---

Ready to leverage AI for your construction projects! 🏗️