#!/bin/bash
# View logs for the WhatsApp Summarizer Bot

echo "📋 Viewing bot logs (Press Ctrl+C to exit)..."
echo ""
docker-compose logs -f whatsapp-bot
