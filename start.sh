#!/bin/bash
# Start the WhatsApp Summarizer Bot

echo "🚀 Starting WhatsApp Summarizer Bot..."
docker-compose up -d

echo ""
echo "✅ Bot started successfully!"
echo ""
echo "Useful commands:"
echo "  View logs:     docker-compose logs -f"
echo "  Stop bot:      docker-compose down"
echo "  Restart bot:   docker-compose restart"
echo "  Check status:  docker-compose ps"
echo ""
echo "Health check:  curl http://localhost:5000/health"
