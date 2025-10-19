#!/bin/bash
# Complete deployment script for WhatsApp Summarizer Bot

set -e

echo "=========================================="
echo "  WhatsApp Summarizer Bot"
echo "  Complete Deployment Script"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check prerequisites
echo "Step 1: Checking prerequisites..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    echo "Please install Docker from: https://docs.docker.com/get-docker/"
    exit 1
fi
print_success "Docker is installed"

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed"
    echo "Please install Docker Compose from: https://docs.docker.com/compose/install/"
    exit 1
fi
print_success "Docker Compose is installed"

# Check if .env exists
echo ""
echo "Step 2: Checking configuration..."
if [ ! -f .env ]; then
    print_warning ".env file not found"
    echo "Creating .env from template..."
    cp .env.example .env
    print_success ".env file created"
    echo ""
    print_warning "IMPORTANT: You must edit .env with your credentials before proceeding!"
    echo ""
    echo "Required configuration:"
    echo "  1. TWILIO_ACCOUNT_SID - From Twilio Console"
    echo "  2. TWILIO_AUTH_TOKEN - From Twilio Console"
    echo "  3. TWILIO_WHATSAPP_NUMBER - Your Twilio WhatsApp number"
    echo "  4. LLM_PROVIDER - Choose: openai, claude, gemini, or local"
    echo "  5. API Key for your chosen LLM provider"
    echo ""
    echo "Optional:"
    echo "  - TARGET_NUMBERS - WhatsApp numbers for daily summaries"
    echo "  - DAILY_SUMMARY_TIME - Time for daily summary (default: 23:59)"
    echo ""
    read -p "Press Enter after you've edited .env, or Ctrl+C to exit..."
else
    print_success ".env file exists"
fi

# Validate critical env vars
echo ""
echo "Step 3: Validating configuration..."
source .env

if [ -z "$TWILIO_ACCOUNT_SID" ] || [ "$TWILIO_ACCOUNT_SID" = "your_twilio_account_sid" ]; then
    print_error "TWILIO_ACCOUNT_SID not configured in .env"
    exit 1
fi
print_success "Twilio credentials configured"

if [ -z "$LLM_PROVIDER" ]; then
    print_error "LLM_PROVIDER not set in .env"
    exit 1
fi
print_success "LLM provider set to: $LLM_PROVIDER"

# Check LLM API key based on provider
case "$LLM_PROVIDER" in
    openai)
        if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_openai_api_key" ]; then
            print_error "OPENAI_API_KEY not configured in .env"
            exit 1
        fi
        ;;
    claude)
        if [ -z "$ANTHROPIC_API_KEY" ] || [ "$ANTHROPIC_API_KEY" = "your_anthropic_api_key" ]; then
            print_error "ANTHROPIC_API_KEY not configured in .env"
            exit 1
        fi
        ;;
    gemini)
        if [ -z "$GOOGLE_API_KEY" ] || [ "$GOOGLE_API_KEY" = "your_google_api_key" ]; then
            print_error "GOOGLE_API_KEY not configured in .env"
            exit 1
        fi
        ;;
    local)
        print_warning "Using local LLM - make sure your local LLM server is running"
        ;;
    *)
        print_error "Invalid LLM_PROVIDER: $LLM_PROVIDER (must be: openai, claude, gemini, or local)"
        exit 1
        ;;
esac
print_success "LLM API key configured"

# Create data directory
echo ""
echo "Step 4: Creating data directory..."
mkdir -p data
print_success "Data directory created"

# Build Docker image
echo ""
echo "Step 5: Building Docker image..."
docker-compose build
print_success "Docker image built"

# Start the bot
echo ""
echo "Step 6: Starting the bot..."
docker-compose up -d
print_success "Bot started"

# Wait for bot to be ready
echo ""
echo "Step 7: Waiting for bot to be ready..."
sleep 3

# Check if bot is running
if ! docker-compose ps | grep -q "Up"; then
    print_error "Bot failed to start"
    echo "Check logs with: docker-compose logs"
    exit 1
fi
print_success "Bot is running"

# Health check
echo ""
echo "Step 8: Performing health check..."
MAX_RETRIES=5
RETRY_COUNT=0
while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if curl -s http://localhost:5000/health > /dev/null 2>&1; then
        print_success "Health check passed"
        break
    fi
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -lt $MAX_RETRIES ]; then
        echo "Waiting for bot to be ready... ($RETRY_COUNT/$MAX_RETRIES)"
        sleep 2
    else
        print_warning "Health check timeout (bot may still be starting)"
    fi
done

# Final status
echo ""
echo "=========================================="
echo "  Deployment Complete! 🎉"
echo "=========================================="
echo ""
echo "Bot Status:"
docker-compose ps
echo ""
echo "Configuration:"
echo "  • Bot Name: $BOT_NAME"
echo "  • LLM Provider: $LLM_PROVIDER"
echo "  • Daily Summary Time: ${DAILY_SUMMARY_TIME:-23:59}"
echo "  • Webhook Port: ${FLASK_PORT:-5000}"
echo ""
echo "Next Steps:"
echo ""
echo "1. Configure Twilio Webhook:"
if command -v ngrok &> /dev/null; then
    echo "   For local development:"
    echo "   → Run: ngrok http ${FLASK_PORT:-5000}"
    echo "   → Copy the https URL"
else
    echo "   Install ngrok for local development:"
    echo "   → Download from: https://ngrok.com/download"
    echo "   → Run: ngrok http ${FLASK_PORT:-5000}"
fi
echo "   For production:"
echo "   → Use: http://your-domain.com/webhook"
echo ""
echo "2. Set webhook in Twilio Console:"
echo "   → Go to: https://console.twilio.com/"
echo "   → Messaging → Settings → WhatsApp sandbox"
echo "   → Set webhook URL"
echo ""
echo "3. Test the bot:"
echo "   Send a WhatsApp message to your Twilio number:"
echo "   → /$BOT_NAME help"
echo ""
echo "Useful Commands:"
echo "  • View logs:    docker-compose logs -f"
echo "  • Stop bot:     docker-compose down"
echo "  • Restart bot:  docker-compose restart"
echo "  • Health check: curl http://localhost:${FLASK_PORT:-5000}/health"
echo ""
echo "Documentation:"
echo "  • README.md        - Complete guide"
echo "  • QUICKSTART.md    - Quick setup guide"
echo "  • ARCHITECTURE.md  - Technical details"
echo "  • TESTING.md       - Testing guide"
echo ""
print_success "Happy summarizing! 🤖"
