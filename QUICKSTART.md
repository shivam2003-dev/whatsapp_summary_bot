# Quick Start Guide 🚀

## 5-Minute Setup

### Step 1: Prerequisites
- Docker installed ([Download Docker](https://docs.docker.com/get-docker/))
- Twilio account with WhatsApp access
- One of: OpenAI, Claude, Gemini API key, or local LLM running

### Step 2: Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env
```

**Minimum required configuration:**
```env
# Twilio (Get from https://console.twilio.com)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# LLM Provider
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# Your WhatsApp number (for daily summaries)
TARGET_NUMBERS=whatsapp:+1234567890
```

### Step 3: Deploy

```bash
# Run setup script
./setup.sh

# Start the bot
./start.sh

# View logs
./logs.sh
```

### Step 4: Configure Twilio Webhook

**For Local Development (using ngrok):**
```bash
# Install ngrok if not already installed
# Download from: https://ngrok.com/download

# Start ngrok tunnel
ngrok http 5000

# Copy the ngrok URL (e.g., https://abc123.ngrok.io)
# Go to Twilio Console → Messaging → Settings
# Set webhook: https://abc123.ngrok.io/webhook
```

**For Production:**
```
# Set webhook in Twilio to:
https://your-domain.com/webhook
```

### Step 5: Test It!

Send a WhatsApp message to your Twilio number:
```
/summarizer help
```

You should receive a help message back!

## Usage Examples

```
/summarizer 1hr      → Summary of last hour
/summarizer 3hr      → Summary of last 3 hours
/summarizer 24hr     → Summary of last day
/summarizer help     → Show help
```

## Common Issues

### "Configuration validation failed"
- Check all required fields in `.env`
- Verify API keys are correct

### "Message not received"
- Verify webhook URL is accessible
- Check Twilio webhook settings
- View logs: `./logs.sh`

### "LLM API error"
- Verify API key is valid
- Check you have credits/quota
- Try different provider

## Next Steps

- ✅ Bot receives and stores messages
- ✅ Responds to summary commands
- ✅ Sends daily summaries at 23:59
- 📖 Read full README.md for advanced configuration

## Support

- Check logs: `./logs.sh`
- Health check: `curl http://localhost:5000/health`
- Stop bot: `./stop.sh`
- Restart: `docker-compose restart`

---

Need help? Check the full README.md or open an issue!
