# Ganda-Gemma 2G Platform

A comprehensive 2G AI platform that brings artificial intelligence to rural African communities through basic mobile phones. The solution leverages the ganda-gemma model to provide agricultural, health, and education services via USSD, SMS, and WhatsApp channels using Africa's Talking APIs.

## Features

- **Multi-Channel Access**: USSD (*123#), SMS, and WhatsApp support
- **AI-Powered Responses**: Integration with ganda-gemma model for Luganda/English responses
- **Domain Expertise**: Specialized services for agriculture, health, and education
- **2G Optimized**: Designed for low-bandwidth, unreliable networks
- **Session Management**: Redis-based session handling for conversation continuity
- **Analytics**: Usage tracking and performance monitoring

## Architecture

```
User Layer (2G Phones) → Africa's Talking APIs → Flask Application → AI Services
                                                        ↓
                                              Session Management (Redis)
                                                        ↓
                                              Domain Services (Agriculture/Health/Education)
```

## Quick Start

### Prerequisites

- Python 3.9+
- Redis server
- Africa's Talking account
- Ganda-Gemma API access

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ganda-gemma-2g-platform
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. Start Redis (required for session management):
```bash
redis-server
```

6. Run the application:
```bash
python main.py
```

The application will start on `http://localhost:5000`

## Ollama and Ganda-Gemma Model Setup

### Enhanced, Repeatable Guide to Downloading and Setting Up the Ganda-Gemma Model

Based on successful implementation steps, this guide provides detailed, self-contained instructions for setting up the Ganda-Gemma model with Ollama. This version includes clear explanations, prerequisites, troubleshooting tips, and exact commands for easy copy-paste. It's structured for repeatability—e.g., if you need to do this on another machine or after a reset.

**Key Features**:
- **Structure**: Numbered sub-steps, prerequisites, and verification checks.
- **Explanations**: Why it works, what to expect, and how to handle errors.
- **Safety**: Emphasize token security and backups.
- **Flexibility**: Options for quantized models (smaller size) and resuming downloads.
- **Assumptions**: You're on macOS (Homebrew), with a virtual env (`venv`), and ~5GB+ free space (F32 model is 4GB; check with `df -h ~`).

#### Prerequisites
- **Hugging Face Account**: Logged in at huggingface.co with access to the private repo (CraneAILabs/ganda-gemma-1b-GGUF). If not, request from teammate.
- **Token**: Use your "gandagemma" token: `hf_YOUR_TOKEN_HERE` (store in a secure place like a password manager; regenerate if compromised).
- **Tools Installed**: `huggingface-cli` (via `pip install huggingface_hub`), Ollama (via `brew install ollama`).
- **Disk Space**: At least 5GB free in `~/Downloads` (model + copies). Check: `df -h ~`—free up if <5Gi (e.g., `rm -rf ~/Downloads/old-files`).
- **Virtual Env**: Activated with `source venv/bin/activate`.
- **Backup**: Before starting, back up any existing models/downloads.

If prerequisites fail, stop and fix (e.g., `pip install huggingface_hub`).

#### Step 1: Set Up Authentication with Hugging Face Token
**Why**: HF requires a token for private/gated repos. This step logs you in once, saving the token securely.

1. Set the token as an environment variable (temporary; for security):
   ```bash
   export HUGGINGFACE_HUB_TOKEN="hf_YOUR_TOKEN_HERE"
   ```

2. Authenticate using the CLI (non-interactive to avoid input issues):
   ```bash
   source venv/bin/activate
   huggingface-cli login --token hf_YOUR_TOKEN_HERE --add-to-git-credential
   ```

   - **Expected Output**: "Token saved to ~/.cache/huggingface/token" or similar. May warn about deprecation—ignore if login succeeds.
   - **Verification**: Run `huggingface-cli whoami`—should show your username (KatoStevenMubiru).
   - **Troubleshooting**: If "error: unrecognized arguments", use `hf auth login --token ...` (newer alias). If token invalid, regenerate with read permissions for gated repos.

3. Persist for future sessions (optional): Add `export HUGGINGFACE_HUB_TOKEN=...` to `~/.zshrc` or `~/.bash_profile`, then `source ~/.zshrc`.

#### Step 2: Verify Repository Access
**Why**: Confirms token works and repo/files exist before downloading (avoids wasting time/bandwidth).

1. Query repo metadata:
   ```bash
   curl -H "Authorization: Bearer hf_YOUR_TOKEN_HERE" "https://huggingface.co/api/models/CraneAILabs/ganda-gemma-1b-GGUF"
   ```

   - **Expected Output**: JSON with model details, including files like "F32/ganda-gemma-1b-f32.gguf".
   - **Troubleshooting**: If 401 (unauthorized), check token permissions or repo access (teammate grant). If 404, confirm slug (case-sensitive: CraneAILabs, not craneailabs).

#### Step 3: Download the Model
**Why**: Gets the GGUF file locally. F32 is full precision (accurate but large ~4GB); use Q4_K_M (~1GB, quantized but good quality) if space low.

1. Create download directory (if not exists):
   ```bash
   mkdir -p ~/Downloads/ganda-gemma-model
   ```

2. Download F32 variant:
   ```bash
   source venv/bin/activate
   huggingface-cli download CraneAILabs/ganda-gemma-1b-GGUF F32/ganda-gemma-1b-f32.gguf --local-dir ~/Downloads/ganda-gemma-model
   ```

   - **Expected Output**: Progress bar; resumes if interrupted (e.g., "resume from 4006076608/4006076608").
   - **Alternative for Smaller Model** (if space error): Replace with `Q4_K_M/ganda-gemma-1b-q4_k_m.gguf` (adjust Modelfile in Step 4 accordingly).
   - **Troubleshooting**: If interrupted, re-run—it resumes. If "no space left", free space (e.g., `diskutil apfs resizeContainer disk1 0` on macOS for more space). If 401, redo auth.

3. Verify download:
   ```bash
   ls -lh ~/Downloads/ganda-gemma-model/F32/ganda-gemma-1b-f32.gguf
   ```
   - Expected: File ~4GB.

#### Step 4: Import Model into Ollama
**Why**: Ollama needs a Modelfile to wrap the GGUF for running/inference.

1. Create Modelfile in the download dir:
   ```bash
   cd ~/Downloads/ganda-gemma-model
   cat <<EOF > Modelfile
FROM ./F32/ganda-gemma-1b-f32.gguf
TEMPLATE """{{ bos_token }}
{%- if messages[0]['role'] == 'system' -%}
    {%- if messages[0]['content'] is string -%}
        {%- set first_user_prefix = messages[0]['content'] + '\n\n' -%}
    {%- else -%}
        {%- set first_user_prefix = messages[0]['content'][0]['text'] + '\n\n' -%}
    {%- endif -%}
    {%- set loop_messages = messages[1:] -%}
{%- else -%}
    {%- set loop_messages = messages -%}
    {%- set first_user_prefix = "" -%}
{%- endif -%}
{{ first_user_prefix }}
{%- for message in loop_messages -%}
    {%- if message['role'] == 'user' -%}
        {%- set content = 'Human: ' + message['content'] -%}
    {%- elif message['role'] == 'assistant' -%}
        {%- set content = 'AI: ' + message['content'] + eos_token -%}
    {%- endif -%}
    {{ content }}
{%- endfor -%}
{%- if add_generation_prompt -%}
    AI:
{%- endif -%}"""
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 50
PARAMETER stop "Human:"
PARAMETER stop "AI:"
PARAMETER stop "<|endoftext|>"
EOF
   ```

   - **Explanation**: This is a basic template for Gemma (handles chat format, parameters for generation quality). Adjust if your model needs custom (e.g., for Luganda bias).

2. Create Ollama model:
   ```bash
   ollama create ganda-gemma -f Modelfile
   ```

   - **Expected Output**: Copies components; may take minutes if large.
   - **Troubleshooting**: If "out of space", use smaller quant or free space. If copy fails, ensure GGUF file is valid (check with `file ganda-gemma-1b-f32.gguf`—should be "GGUF model").

3. Verify:
   ```bash
   ollama list  # Shows "ganda-gemma:latest"
   ```

#### Step 5: Test and Integrate
1. Run model:
   ```bash
   ollama run ganda-gemma "Emmere ki ezirungi okusimba mu Luganda?"
   ```

2. Update `.env` for platform:
   ```
   GANDA_GEMMA_URL=http://localhost:11434/api/generate
   GANDA_GEMMA_API_KEY=""
   ```

3. Restart/test app as before.

This guide is now foolproof—repeat anytime by copying commands. If space errors recur, prioritize Q4_K_M.

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Africa's Talking Configuration
AT_USERNAME=sandbox
AT_API_KEY=your_sandbox_api_key
AT_SHORTCODE=*123*456#

# For production, use:
# AT_API_KEY=atsk_5118c5c1d7f49b8f9a5fb7aa79857eb41e1c508d782e79f0b8d90f21a55352708eafc272

# Ganda-Gemma AI Configuration (using Ollama)
GANDA_GEMMA_URL=http://localhost:11434/api/generate
GANDA_GEMMA_API_KEY=""

# Database Configuration
REDIS_URL=redis://localhost:6379

# Application Settings
SECRET_KEY=your-secret-key-change-in-production
ENVIRONMENT=development
DEBUG=true
```

### Africa's Talking Setup

1. Sign up at [Africa's Talking](https://africastalking.com)
2. Get your API key from the dashboard
3. Set up USSD code (e.g., *123*456#)
4. Configure webhooks:
   - USSD: `http://your-domain.com/api/ussd/`
   - SMS: `http://your-domain.com/api/sms/`

## API Endpoints

### USSD Service
- `POST /api/ussd/` - Main USSD webhook
- `GET /api/ussd/health` - Health check
- `POST /api/ussd/test` - Test endpoint

### SMS Service  
- `POST /api/sms/` - SMS webhook
- `POST /api/sms/send` - Send SMS manually
- `GET /api/sms/health` - Health check

### WhatsApp Service
- `POST /api/whatsapp/` - WhatsApp webhook
- `GET /api/whatsapp/health` - Health check

### Admin Panel
- `GET /admin/` - Dashboard overview
- `GET /admin/sessions` - View active sessions
- `POST /admin/sessions/cleanup` - Cleanup expired sessions
- `GET /admin/config` - View configuration
- `POST /admin/test/ai` - Test AI service
- `POST /admin/test/sms` - Test SMS sending

### Health Check
- `GET /health` - Overall system health

## Usage Examples

### Testing USSD Flow

```bash
curl -X POST http://localhost:5000/api/ussd/test \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "test_session_123",
    "phoneNumber": "+256701234567",
    "text": "",
    "serviceCode": "*123#"
  }'
```

### Testing SMS

```bash
curl -X POST http://localhost:5000/api/sms/test \
  -H "Content-Type: application/json" \
  -d '{
    "from": "+256701234567",
    "text": "What crops should I plant this season?",
    "to": "40404",
    "id": "test_msg_123"
  }'
```

### Testing AI Service

```bash
curl -X POST http://localhost:5000/admin/test/ai \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Emmere ki ezirungi okusimba mu kiseera kino?",
    "service_type": "agricultural",
    "language": "luganda"
  }'
```

## Services

### Agricultural Service
- Crop planting and harvesting advice
- Disease and pest identification
- Weather-based recommendations
- Market price information
- Emergency response for crop issues

### Health Service (Basic Implementation)
- Health information and tips
- Symptom guidance with doctor recommendations
- Emergency health responses

### Education Service (Basic Implementation)
- Learning support for basic subjects
- Study tips and methods

## Development

### Project Structure

```
ganda-gemma-2g-platform/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration management
│   ├── models/                  # Data models
│   ├── services/                # Business logic
│   │   ├── ai_service.py       # AI integration
│   │   ├── agricultural_service.py
│   │   └── session_manager.py
│   ├── handlers/               # Channel handlers
│   │   ├── ussd_handler.py
│   │   └── sms_handler.py
│   ├── routes/                 # API routes
│   └── utils/                  # Utilities
├── data/                       # Static content
├── main.py                     # Application entry point
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

### Adding New Services

1. Create service in `app/services/`
2. Add handler logic in appropriate channel handler
3. Update routes to include new functionality
4. Add content files in `data/content/`

### Testing

Run the development server:
```bash
python main.py
```

Use the test endpoints to verify functionality:
- `/api/ussd/test` for USSD testing
- `/api/sms/test` for SMS testing
- `/admin/test/ai` for AI service testing

## Guide to Testing Your Setup in the Africa's Talking Simulator

Africa's Talking provides a free Sandbox Simulator (under Tools in the dashboard) for testing without real phones or costs. It's ideal for your platform—simulate USSD dialing, SMS sending, and check webhook responses. Based on their help docs (e.g., getting started guides), here's how to test:

### Prerequisites for Simulator Testing

**Sandbox Account**: Log in at https://account.africastalking.com/apps/sandbox (free; use your AT_USERNAME=sandbox and AT_API_KEY from .env).

**Expose Local App**: Use ngrok: `ngrok http 5001` (get public URL like https://abc.ngrok-free.app).

**Configure Callbacks in Sandbox**:
- **USSD**: Dashboard > USSD > Service Codes > Create Sandbox Channel > Set Callback URL to `https://your-ngrok/api/ussd/`.
- **SMS**: SMS > Callback URLs > Incoming Messages: `https://your-ngrok/api/sms/`; Delivery Reports: `https://your-ngrok/api/callbacks/delivery`.

**Start Your App**: `source venv/bin/activate && PORT=5001 python main.py &` (ensure Ollama/Redis running: `ollama serve &`, `redis-server &`).

**Model Ready**: Ollama running with ganda-gemma pulled (test: `ollama run ganda-gemma "Test prompt"`).

### Step-by-Step Testing in Simulator

#### Access the Simulator:
Go to Dashboard > Tools > Simulator (or direct: https://simulator.sandbox.africastalking.com/).
It's a web-based tool mimicking phone interactions—no real SIM needed.

#### Test USSD:
1. Select "USSD" tab.
2. Enter your service code (e.g., *123# from dashboard).
3. Click "Dial" → Simulator shows initial response (e.g., your main menu: "CON Karibu ku Ganda-Gemma!").
4. Input menu choices (e.g., "1" for agriculture) → Simulator sends to your callback; app processes (AI via Ollama) and responds (e.g., "CON Londoola ku by'obulimi:").
5. Test flow: Enter "1*1" (quick topic) → Expect AI response like farming advice.
6. Verification: Check app logs for sessionId, text parsing; simulator shows "CON"/"END".

#### Test SMS:
1. Select "SMS" tab.
2. Set "From" (simulated phone, e.g., +256123456789) and "To" (your shortcode from dashboard).
3. Send message (e.g., "Emmere ki ezirungi okusimba?") → Simulator sends to callback; app detects "agricultural", queries Ollama, "sends" response back (visible in simulator).
4. Test delivery: Simulator/logs show status (e.g., "Success"); if failed, check callbacks.

### Troubleshooting in Simulator:

**No Response**: Check ngrok URL active, callbacks set correctly. Test local: `curl -X POST https://your-ngrok/api/ussd/ -d "sessionId=test&text=1"`.

**Errors**: Simulator shows timeouts/failures; logs reveal (e.g., AI error → fallback "Waliwo ensobi").

**Multi-Step**: For USSD, simulate full session (inputs concatenated with *); end with "0" (exit).

**Limits**: Sandbox quotas (e.g., 10 sims/day)—if hit, wait or use production keys.

### Advanced Testing:
- **Combine**: USSD query → SMS notification (if implemented).
- **Edge Cases**: Empty text (initial menu), invalid input (fallback), timeouts (app handles with "END").
- **Monitor**: Use dashboard analytics or your `/admin/` for usage.

This ensures your setup works end-to-end. If issues, share simulator errors/logs!

## Production Deployment

### Environment Setup

1. Set production environment variables
2. Use production Africa's Talking API key
3. Configure secure Redis connection
4. Set up SSL/HTTPS
5. Configure proper logging

### Running with Gunicorn

```bash
gunicorn --bind 0.0.0.0:5000 --workers 3 --timeout 60 main:app
```

### Webhook Configuration

Configure Africa's Talking webhooks to point to your production URLs:
- USSD: `https://your-domain.com/api/ussd/`
- SMS: `https://your-domain.com/api/sms/`

## Monitoring

### Health Checks
- `/health` - Overall system health
- `/api/ussd/health` - USSD service health
- `/api/sms/health` - SMS service health

### Analytics
The system logs interactions and performance metrics. View analytics through:
- Application logs
- Redis-stored metrics
- Admin dashboard (`/admin/stats`)

## Support

For issues and questions:
1. Check the logs in the application
2. Verify configuration in `.env`
3. Test individual services using test endpoints
4. Check Africa's Talking webhook delivery

## License

[Your License Here]

## Contributing

[Contributing Guidelines Here]