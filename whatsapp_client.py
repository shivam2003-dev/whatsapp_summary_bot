"""
WhatsApp client using Twilio API.
"""
from typing import Optional
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from config import Config


class WhatsAppClient:
    """WhatsApp client for sending and receiving messages via Twilio."""
    
    def __init__(self):
        """Initialize Twilio client."""
        self.account_sid = Config.TWILIO_ACCOUNT_SID
        self.auth_token = Config.TWILIO_AUTH_TOKEN
        self.whatsapp_number = Config.TWILIO_WHATSAPP_NUMBER
        
        self.client = Client(self.account_sid, self.auth_token)
    
    def send_message(self, to_number: str, body: str) -> Optional[str]:
        """
        Send a WhatsApp message.
        
        Args:
            to_number: Recipient's WhatsApp number (format: whatsapp:+1234567890)
            body: Message content
            
        Returns:
            Message SID if successful, None otherwise
        """
        try:
            message = self.client.messages.create(
                from_=self.whatsapp_number,
                to=to_number,
                body=body
            )
            return message.sid
        except TwilioRestException as e:
            print(f"Error sending WhatsApp message: {e}")
            return None
    
    def send_summary(self, to_number: str, summary: str, hours: int):
        """
        Send a formatted summary message.
        
        Args:
            to_number: Recipient's WhatsApp number
            summary: Summary text from LLM
            hours: Number of hours covered in the summary
        """
        message = f"📊 *Summary of last {hours} hour(s)*\n\n{summary}"
        return self.send_message(to_number, message)
    
    def send_daily_summary(self, to_number: str, summary: str):
        """
        Send a daily summary message.
        
        Args:
            to_number: Recipient's WhatsApp number
            summary: Summary text from LLM
        """
        message = f"🌙 *Daily Summary (Last 24 Hours)*\n\n{summary}"
        return self.send_message(to_number, message)
    
    def send_error_message(self, to_number: str, error_msg: str):
        """
        Send an error message to the user.
        
        Args:
            to_number: Recipient's WhatsApp number
            error_msg: Error message to send
        """
        message = f"❌ Error: {error_msg}"
        return self.send_message(to_number, message)
    
    def send_help_message(self, to_number: str):
        """
        Send help/usage information.
        
        Args:
            to_number: Recipient's WhatsApp number
        """
        bot_name = Config.BOT_NAME
        help_text = f"""
📖 *WhatsApp Summarizer Bot Help*

*Commands:*
• `/{bot_name} <X>hr` - Get summary of last X hours
  Example: /{bot_name} 3hr
  
• `/{bot_name} help` - Show this help message

*Features:*
• Automatic daily summary at {Config.DAILY_SUMMARY_TIME}
• Summarizes all your chat messages
• Powered by AI

*Examples:*
/{bot_name} 1hr - Last 1 hour
/{bot_name} 6hr - Last 6 hours
/{bot_name} 24hr - Last 24 hours
"""
        return self.send_message(to_number, help_text.strip())
