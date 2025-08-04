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

# Ganda-Gemma AI Configuration
GANDA_GEMMA_URL=https://your-ganda-gemma-api.com/generate
GANDA_GEMMA_API_KEY=your_ganda_gemma_api_key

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