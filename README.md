# WhatsApp Summarizer Bot 🤖

A powerful, fully Dockerized WhatsApp bot that automatically summarizes chat messages using AI. Supports multiple LLM providers (OpenAI, Claude, Gemini, Local LLMs) and sends daily summaries at a scheduled time.

## ✨ Features

- 📊 **On-Demand Summaries**: Request summaries for any time period (e.g., `/summarizer 3hr`)
- 🌙 **Automatic Daily Summaries**: Get daily summaries at 23:59 (configurable)
- 🔄 **Multiple LLM Support**: Use OpenAI, Claude, Gemini, or local LLMs (Ollama, LM Studio, etc.)
- 💾 **Message Storage**: All messages stored in SQLite database
- 🐳 **Fully Dockerized**: Easy deployment with Docker and Docker Compose
- ⚙️ **Environment-Based Config**: All settings via `.env` file
- 🔌 **Webhook Support**: Receives messages via Twilio webhook

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│  WhatsApp   │─────▶│  Twilio API  │─────▶│   Webhook   │
│    User     │◀─────│              │◀─────│   (Flask)   │
└─────────────┘      └──────────────┘      └─────────────┘
                                                   │
                     ┌─────────────────────────────┼──────────────────┐
                     │                             │                  │
                     ▼                             ▼                  ▼
              ┌──────────────┐            ┌──────────────┐   ┌──────────────┐
              │   Database   │            │  Bot Handler │   │   Scheduler  │
              │   (SQLite)   │            │              │   │   (Daily)    │
              └──────────────┘            └──────────────┘   └──────────────┘
                                                   │
                                                   ▼
                                          ┌──────────────┐
                                          │ LLM Service  │
                                          │ (OpenAI/     │
                                          │  Claude/     │
                                          │  Gemini/     │
                                          │  Local)      │
                                          └──────────────┘
```

## 📋 Prerequisites

### Required
- Docker and Docker Compose
- Twilio account with WhatsApp API access
- At least one LLM API key (OpenAI, Claude, Gemini, or local LLM server)

### Twilio Setup
1. Sign up at [Twilio](https://www.twilio.com/)
2. Enable WhatsApp sandbox or get approved for WhatsApp Business API
3. Get your Account SID and Auth Token
4. Note your Twilio WhatsApp number

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone or navigate to the project directory
cd whatsapp_bot

# Copy environment template
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` file with your credentials:

```env
# Twilio Configuration
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
BOT_NAME=summarizer

# Your WhatsApp Number (for daily summaries)
TARGET_NUMBERS=whatsapp:+1234567890

# Choose LLM Provider: openai, claude, gemini, or local
LLM_PROVIDER=openai

# OpenAI (if using OpenAI)
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4-turbo-preview

# Daily Summary Time (24-hour format)
DAILY_SUMMARY_TIME=23:59
```

### 3. Deploy with Docker

```bash
# Build and start the bot
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop the bot
docker-compose down
```

### 4. Configure Twilio Webhook

1. Go to Twilio Console → Messaging → Settings
2. Set webhook URL: `http://your-server-ip:5000/webhook`
3. Method: POST

For local development, use [ngrok](https://ngrok.com/):
```bash
ngrok http 5000
# Use the ngrok URL as your webhook
```

## 📱 Usage

### Commands

Send these commands via WhatsApp:

```
/summarizer 3hr     - Get summary of last 3 hours
/summarizer 24hr    - Get summary of last 24 hours
/summarizer help    - Show help message
```

### Daily Summaries

The bot automatically sends a daily summary at the configured time (default: 23:59) to all numbers listed in `TARGET_NUMBERS`.

## 🔧 Configuration Options

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `TWILIO_ACCOUNT_SID` | Twilio Account SID | - | ✅ |
| `TWILIO_AUTH_TOKEN` | Twilio Auth Token | - | ✅ |
| `TWILIO_WHATSAPP_NUMBER` | Twilio WhatsApp number | - | ✅ |
| `BOT_NAME` | Bot command name | `summarizer` | ❌ |
| `TARGET_NUMBERS` | Comma-separated WhatsApp numbers | - | ❌ |
| `LLM_PROVIDER` | LLM provider (openai/claude/gemini/local) | `openai` | ✅ |
| `DAILY_SUMMARY_TIME` | Time for daily summary (HH:MM) | `23:59` | ❌ |
| `DEFAULT_SUMMARY_HOURS` | Default hours for daily summary | `24` | ❌ |
| `TIMEZONE` | Timezone for scheduling | `UTC` | ❌ |
| `FLASK_PORT` | Server port | `5000` | ❌ |

### LLM Providers

#### OpenAI
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_BASE_URL=https://api.openai.com/v1
```

#### Claude (Anthropic)
```env
LLM_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-sonnet-20240229
```

#### Gemini (Google)
```env
LLM_PROVIDER=gemini
GOOGLE_API_KEY=AIza...
GEMINI_MODEL=gemini-pro
```

#### Local LLM (Ollama, LM Studio, etc.)
```env
LLM_PROVIDER=local
LOCAL_LLM_BASE_URL=http://localhost:11434/v1
LOCAL_LLM_MODEL=llama2
LOCAL_LLM_API_KEY=not-needed
```

## � Documentation

Comprehensive documentation is available in the `docs/` folder:

- **[Quick Start Guide](docs/QUICKSTART.md)** - Get started in 5 minutes
- **[Architecture Overview](docs/ARCHITECTURE.md)** - System design and components
- **[Usage Guide](docs/HOW_TO_USE.txt)** - Detailed usage instructions
- **[Testing Guide](docs/TESTING.md)** - How to test the bot
- **[Group Chat Guide](docs/GROUP_CHAT_GUIDE.md)** - Adding bot to WhatsApp groups
- **[Contributing](docs/CONTRIBUTING.md)** - Contribution guidelines
- **[Project Files](docs/FILES.md)** - Detailed file descriptions

## �🗂️ Project Structure

```
whatsapp_bot/
├── main.py                 # Main application entry point
├── config.py              # Configuration management
├── database.py            # Database models and operations
├── llm_service.py         # LLM abstraction layer
├── whatsapp_client.py     # Twilio WhatsApp client
├── bot_handler.py         # Command handler and message processing
├── scheduler.py           # Daily summary scheduler
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image configuration
├── docker-compose.yml    # Docker Compose setup
├── .env.example          # Environment template
├── .github/workflows/    # GitHub Actions CI/CD
└── docs/                 # Comprehensive documentation
```

## 🐳 Docker Deployment

### Local Deployment

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f whatsapp-bot

# Restart
docker-compose restart

# Stop
docker-compose down
```

### Production Deployment

For production, consider:

1. **Reverse Proxy**: Use Nginx/Caddy for HTTPS
2. **Process Manager**: Use supervisor or systemd
3. **Monitoring**: Add health checks and logging
4. **Backup**: Regular database backups

Example with Nginx:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Cloud Deployment

#### Railway
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

#### Heroku
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set TWILIO_ACCOUNT_SID=xxx
# ... set all required env vars

# Deploy
git push heroku main
```

#### DigitalOcean/AWS/GCP
Use Docker Compose on a VM:
```bash
# SSH into your server
ssh user@your-server

# Clone repo
git clone <your-repo>
cd whatsapp_bot

# Setup environment
nano .env

# Run
docker-compose up -d
```

## 🔍 Troubleshooting

### Bot not receiving messages
- Check webhook URL in Twilio console
- Verify webhook endpoint is accessible: `curl http://your-url/health`
- Check Docker logs: `docker-compose logs -f`

### LLM errors
- Verify API key is correct
- Check API quota/limits
- Test with different provider: change `LLM_PROVIDER` in `.env`

### Database issues
- Check data directory permissions
- Delete database to reset: `rm data/whatsapp_bot.db`
- Restart container: `docker-compose restart`

### Daily summaries not sending
- Verify `DAILY_SUMMARY_TIME` format (HH:MM)
- Check `TARGET_NUMBERS` is set correctly
- View scheduler logs in container logs

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Bot information |
| `/webhook` | POST | Twilio webhook for messages |
| `/health` | GET | Health check |

## 🔒 Security Best Practices

1. **Environment Variables**: Never commit `.env` file
2. **API Keys**: Rotate keys regularly
3. **Webhook Security**: Use Twilio signature validation (implement if needed)
4. **HTTPS**: Always use HTTPS in production
5. **Firewall**: Restrict webhook endpoint to Twilio IPs

## 🧪 Development

### Run Locally (without Docker)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
nano .env

# Run
python main.py
```

### Testing

```bash
# Test health endpoint
curl http://localhost:5000/health

# Test webhook (simulate Twilio)
curl -X POST http://localhost:5000/webhook \
  -d "MessageSid=SM123" \
  -d "From=whatsapp:+1234567890" \
  -d "To=whatsapp:+14155238886" \
  -d "Body=/summarizer 3hr"
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- [Twilio](https://www.twilio.com/) for WhatsApp API
- [OpenAI](https://openai.com/), [Anthropic](https://anthropic.com/), [Google](https://ai.google.dev/) for LLM APIs
- [Ollama](https://ollama.ai/) for local LLM support

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review troubleshooting section

---

**Built with ❤️ for automated WhatsApp chat summarization**
