#!/bin/bash
# Setup script for WhatsApp Summarizer Bot

set -e

echo "======================================"
echo "WhatsApp Summarizer Bot - Setup"
echo "======================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file with your configuration:"
    echo "   - TWILIO_ACCOUNT_SID"
    echo "   - TWILIO_AUTH_TOKEN"
    echo "   - TWILIO_WHATSAPP_NUMBER"
    echo "   - LLM_PROVIDER and corresponding API key"
    echo "   - TARGET_NUMBERS (optional, for daily summaries)"
    echo ""
    echo "Run 'nano .env' or 'vim .env' to edit the configuration."
    echo ""
    exit 0
else
    echo "✅ .env file already exists"
    echo ""
fi

# Create data directory
echo "📁 Creating data directory..."
mkdir -p data
echo "✅ Data directory created"
echo ""

# Build Docker image
echo "🐳 Building Docker image..."
docker-compose build
echo "✅ Docker image built successfully"
echo ""

echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Review your .env configuration"
echo "2. Start the bot: docker-compose up -d"
echo "3. Check logs: docker-compose logs -f"
echo "4. Configure Twilio webhook to point to your server"
echo ""
echo "For more information, see README.md"
