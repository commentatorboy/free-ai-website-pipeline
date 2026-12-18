# Hermes Agent + FreeLLMAPI Setup Tutorial

This repository contains a step-by-step guide for setting up Hermes Agent with FreeLLMAPI, including skill configuration, custom endpoint setup, and provider key management.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Install Hermes Agent](#install-hermes-agent)
3. [Configure Hermes Skills and Capabilities](#configure-hermes-skills-and-capabilities)
4. [Set Up Custom Endpoint](#set-up-custom-endpoint)
5. [Install and Configure FreeLLMAPI](#install-and-configure-freellmapi)
6. [Provider Keys JSON File](#provider-keys-json-file)
7. [Verification](#verification)
8. [Project Structure](#project-structure)

---

## Prerequisites

- Windows 11 (or WSL2 with Linux)
- Python 3.11+
- Git
- Administrative rights for installing software

---

## Install Hermes Agent

Hermes Agent is already included in the Hermes desktop app installation.

### Verify Installation

```bash
hermes-agent --version
# Output: Hermes Agent v0.0.0 (2026.9.24)
```

### Check Hermes Directory Structure

Your Hermes installation is located at:
```
C:\Users\<your-user>\AppData\Local\hermes\
```

Key directories:
- `skills/` - Contains all available skills (ui-designer, github, godot, etc.)
- `config.yaml` - Main configuration file
- `.env` - Environment variables for API keys
- `scripts/` - Custom scripts

---

## Configure Hermes Skills and Capabilities

### Available Skills

Hermes comes with pre-installed skills in `C:\Users\<user>\AppData\Local\hermes\skills\`. Each skill is a directory containing a `SKILL.md` file that documents its capabilities.

#### List All Skills

```bash
ls /c/Users/keint/AppData/Local/hermes/skills/
```

#### Read a Skill's Capabilities

Each skill's `SKILL.md` file documents:
- **Name**: The skill identifier
- **Description**: What the skill does
- **Communication Protocol**: Required steps before execution
- **Execution Flow**: Structured approach for tasks
- **Handoff and Documentation**: Output format
- **Integration**: Other skills it collaborates with

Example - UI Designer skill:
```markdown
name: ui-designer
description: 'Expert visual designer specializing in creating intuitive, beautiful, and accessible user interfaces.'
```

### Enable/Disable Skills

Skills are loaded automatically from the `skills/` directory. To add a new skill:

1. Create a new directory under `skills/`
2. Add a `SKILL.md` file with the required frontmatter
3. Restart Hermes Agent

#### Skill Frontmatter Format

```yaml
name: your-skill-name
description: 'What your skill does'
```

### Custom Skill Creation

To create a custom skill that integrates with your setup:

1. Create directory: `mkdir -p /c/Users/keint/AppData/Local/hermes/skills/my-custom-skill`
2. Create `SKILL.md` with your skill documentation
3. The skill will be automatically discovered and loaded

### Hermes Agent Capabilities

Hermes Agent can:
- Execute skills based on natural language requests
- Route requests to the appropriate skill
- Manage API keys and provider configurations
- Custom endpoint integration
- Skill chaining and composition

---

## Set Up Custom Endpoint

### Configure Custom LLM Endpoint

Hermes Agent supports custom OpenAI-compatible endpoints. Configure in `config.yaml`:

```yaml
model:
  default: auto
  provider: freellmapi
  base_url: http://localhost:3001/v1
  api_mode: chat_completions
  default_headers:
    User-Agent: hermes-agent
  key_env: HERMES_PROVIDER_FREELLMAPI_8BEC29BE_API_KEY

providers:
  omniroute:
    name: omniroute
    base_url: http://localhost:20128
    model: auto/best-coding
    discover_models: true
```

#### Custom Endpoint Configuration

To add your own custom endpoint:

1. Edit `config.yaml` and add a new provider under the `providers:` section
2. Specify `base_url` pointing to your endpoint
3. Set `model: auto/best-whatever` or a specific model ID
4. Restart Hermes Agent

#### Example: Local Ollama Endpoint

```yaml
providers:
  my-ollama:
    name: ollama
    base_url: http://localhost:11434/v1
    model: llama2
    discover_models: false
```

#### Example: Custom OpenAI-compatible Server

```yaml
providers:
  my-custom:
    name: openai
    base_url: http://my-server:8000/v1
    model: gpt-4
    discover_models: false
```

### What the Custom Endpoint Does

- Routes LLM requests to your specified base URL
- Supports automatic failover between multiple providers
- Handles key management and rotation
- Provides a unified OpenAI-compatible interface
- Tracks per-key usage and respects rate limits

---

## Install and Configure FreeLLMAPI

FreeLLMAPI provides a single OpenAI-compatible endpoint that aggregates 87+ free LLM providers behind one key.

### Install FreeLLMAPI

#### Option 1: Using Install Script (Recommended)

```bash
curl -fsSL https://freellmapi.co/install.sh | bash
```

#### Option 2: Manual Installation

1. Download the Windows installer from the [FreeLLMAPI GitHub releases](https://github.com/tashfeenahmed/freellmapi)
2. Or download the portable zip and extract
3. Run `FreeLLMAPI.exe` or `FreeLLMAPI-Setup-<version>.exe`

### Start FreeLLMAPI

After installation, start the service:

```bash
# Using the CLI
freellmapi start

# Or manually run the executable
# Windows: C:\path\to\FreeLLMAPI.exe
# Or via Docker if installed that way
```

### Access the Dashboard

Open your browser and navigate to:
```
http://localhost:3001
```

### Add Provider Keys

1. **Go to the Keys page** in the dashboard
2. **Add keys from different providers** (OpenAI-compatible services with free tiers)
3. **Supported providers include:**
   - OpenAI (with free tier)
   - Anthropic
   - Google Gemini
   - Ollama Cloud
   - Fireworks AI
   - Novita AI
   - And 80+ more

#### Adding Keys - Step by Step

1. In the FreeLLMAPI dashboard, click "Add Key"
2. Select the provider from the list
3. Paste your API key for that provider
4. Save
5. Repeat for additional providers

The system will automatically:
- Route requests to the best available provider
- Fail over when a provider hits its rate limit or quota
- Track usage against each provider's free tier limits

### Configure Hermes to Use FreeLLMAPI

Hermes is already configured to use freellmapi. The `config.yaml` has:

```yaml
model:
  provider: freellmapi
  base_url: http://localhost:3001/v1
```

Set the unified API key:

```bash
set FREELLMAPI_API_KEY=freellmapi-your-unified-key
# Or permanently in .env:
echo "FREELLMAPI_API_KEY=freellmapi-your-unified-key" >> /c/Users/keint/AppData/Local/hermes/.env
```

### What FreeLLMAPI Does

- **Pools 87 free LLM providers** behind a single `/v1` endpoint
- **Smart routing** picks the best available model for each request
- **Automatic failover** switches to the next provider when one is rate-limited
- **Usage tracking** monitors per-key consumption against free-tier caps
- **Single unified key** `freellmapi-...` works for all providers
- **Encrypted key storage** - keys are stored encrypted on disk

---

## Provider Keys JSON File

Create a JSON file containing keys from different LLM providers. This file can be used for backup, migration, or configuration purposes.

### Create `provider-keys.json`

```json
{
  "providers": {
    "openai": {
      "api_key": "sk-YourOpenAIKey",
      "endpoint": "https://api.openai.com/v1",
      "models": ["gpt-4", "gpt-3.5-turbo"]
    },
    "anthropic": {
      "api_key": "anthropic-your-key",
      "endpoint": "https://api.anthropic.com",
      "models": ["claude-3-opus-20240229", "claude-3-sonnet-20240229"]
    },
    "google": {
      "api_key": "your-google-key",
      "endpoint": "https://generativelanguage.googleapis.com/v1beta",
      "models": ["gemini-1.5-flash", "gemini-1.5-pro"]
    },
    "fireworks": {
      "api_key": "your-fireworks-key",
      "endpoint": "https://api.fireworks.ai/v1",
      "models": ["accounts/fireworks/models/llama-v3p1-8b"]
    },
    "ollama": {
      "api_key": "optional-ollama-key",
      "endpoint": "http://localhost:11434/v1",
      "models": ["llama2", "mistral", "phi3"]
    }
  },
  "unified_key": "freellmapi-your-unified-key",
  "primary_endpoint": "http://localhost:3001/v1",
  "created": "2024-01-01T00:00:00Z",
  "description": "Collection of LLM provider keys for Hermes Agent and FreeLLMAPI"
}
```

### Using the Keys File

1. Place `provider-keys.json` in your project root or a known location
2. Reference it in your Hermes configuration or scripts
3. The unified key from FreeLLMAPI (`freellmapi-...`) is the primary key
4. Individual provider keys are available for direct provider access when needed

#### Example Script to Load Keys

```python
import json
from pathlib import Path

keys_path = Path("provider-keys.json")
if keys_path.exists():
    with open(keys_path) as f:
        keys = json.load(f)
    
    unified = keys["unified_key"]
    print(f"Unified key: {unified}")
    
    for name, info in keys["providers"].items():
        print(f"{name}: {info['endpoint']}")
```

---

## Verification

### Verify Hermes Agent is Working

```bash
hermes-agent "Hello, are you working?"
# Should respond with an LLM-powered response
```

### Verify FreeLLMAPI is Running

```bash
# Check if the service is running
curl http://localhost:3001/v1/models

# Should return available models from pooled providers
```

### Test with a Simple Python Script

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:3001/v1",
    api_key="freellmapi-your-unified-key",
)

response = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "Say 'Hello from Hermes!'"}]
)

print(response.choices[0].message.content)
```

### Verify Skills are Loaded

```bash
hermes-agent --list-skills
# Or check via the Hermes dashboard
```

---

## Project Structure

```
HermesFreellmTutorial/
├── README.md                  # This file
├── provider-keys.json         # LLM provider keys JSON
├── hermes-config.yaml         # Custom Hermes config (if needed)
├── skills/
│   └── my-custom-skill/       # Example custom skill
│       └── SKILL.md
└── scripts/
    └── setup-keys.py          # Script to load provider keys
```

### Key Files Description

| File | Purpose |
|------|---------|
| `README.md` | Step-by-step setup guide |
| `provider-keys.json` | JSON file with keys from different LLM providers |
| `hermes-config.yaml` | Custom Hermes Agent configuration |
| `skills/my-custom-skill/SKILL.md` | Custom skill documentation |
| `scripts/setup-keys.py` | Python script to load and validate keys |

---

## Next Steps

1. **Run the full setup** following the steps above
2. **Add your first skill** to extend Hermes capabilities
3. **Experiment with different providers** through the FreeLLMAPI dashboard
4. **Create custom endpoints** for your specific use cases
5. **Contribute skills** back to the Hermes community

---

## Need Help?

- Check the [Hermes Agent Documentation](https://hermes-agent.nousresearch.com/docs)
- Visit the [FreeLLMAPI GitHub](https://github.com/tashfeenahmed/freellmapi)
- Join the [Hermes community](https://hermes-agent.nousresearch.com/docs) for support