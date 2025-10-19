"""
Main application - WhatsApp Summarizer Bot
"""
from flask import Flask, request
from datetime import datetime
import sys

from config import Config
from database import Database
from llm_service import LLMService
from whatsapp_client import WhatsAppClient
from bot_handler import BotCommandHandler
from scheduler import SummaryScheduler


# Initialize Flask app
app = Flask(__name__)

# Initialize components
database = Database()
llm_service = LLMService()
whatsapp_client = WhatsAppClient()
bot_handler = BotCommandHandler(database, llm_service, whatsapp_client)
scheduler = SummaryScheduler(bot_handler)


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Webhook endpoint for receiving WhatsApp messages from Twilio.
    """
    try:
        # Get message data from Twilio
        message_sid = request.form.get('MessageSid')
        from_number = request.form.get('From')
        to_number = request.form.get('To')
        body = request.form.get('Body', '')
        
        if not all([message_sid, from_number, to_number]):
            return 'Missing required fields', 400
        
        print(f"Received message from {from_number}: {body}")
        
        # Handle the message
        bot_handler.handle_message(
            message_sid=message_sid,
            from_number=from_number,
            to_number=to_number,
            body=body,
            timestamp=datetime.utcnow()
        )
        
        return 'OK', 200
        
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return f'Error: {str(e)}', 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'bot_name': Config.BOT_NAME,
        'llm_provider': Config.LLM_PROVIDER
    }


@app.route('/', methods=['GET'])
def index():
    """Root endpoint with bot information."""
    return {
        'name': 'WhatsApp Summarizer Bot',
        'version': '1.0.0',
        'bot_name': Config.BOT_NAME,
        'endpoints': {
            'webhook': '/webhook (POST)',
            'health': '/health (GET)'
        }
    }


def initialize_app():
    """Initialize application and validate configuration."""
    print("=" * 60)
    print("WhatsApp Summarizer Bot")
    print("=" * 60)
    
    try:
        # Validate configuration
        Config.validate()
        print("✓ Configuration validated")
        
        # Initialize database
        print("✓ Database initialized")
        
        # Test LLM service
        print(f"✓ LLM service initialized (Provider: {Config.LLM_PROVIDER})")
        
        # Test WhatsApp client
        print(f"✓ WhatsApp client initialized")
        
        # Schedule daily summaries
        scheduler.schedule_daily_summaries()
        scheduler.start()
        print(f"✓ Daily summaries scheduled at {Config.DAILY_SUMMARY_TIME}")
        
        print("=" * 60)
        print(f"Bot is ready! Listening on {Config.FLASK_HOST}:{Config.FLASK_PORT}")
        print(f"Bot name: /{Config.BOT_NAME}")
        print(f"Webhook URL: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}/webhook")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return False


if __name__ == '__main__':
    # Initialize the application
    if not initialize_app():
        sys.exit(1)
    
    # Run Flask app
    try:
        app.run(
            host=Config.FLASK_HOST,
            port=Config.FLASK_PORT,
            debug=False
        )
    except KeyboardInterrupt:
        print("\nShutting down bot...")
        scheduler.stop()
        print("Bot stopped")
