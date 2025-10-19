"""
Bot command handler and message processing.
"""
import re
from typing import Optional, Tuple
from datetime import datetime

from config import Config
from database import Database, Message
from llm_service import LLMService
from whatsapp_client import WhatsAppClient


class BotCommandHandler:
    """Handle bot commands and process messages."""
    
    def __init__(
        self,
        database: Database,
        llm_service: LLMService,
        whatsapp_client: WhatsAppClient
    ):
        self.db = database
        self.llm = llm_service
        self.whatsapp = whatsapp_client
        self.bot_name = Config.BOT_NAME
    
    def parse_command(self, message_body: str) -> Optional[Tuple[str, Optional[int]]]:
        """
        Parse bot command from message.
        
        Returns:
            Tuple of (command, hours) or None if not a command
            Examples:
            - "/summarizer 3hr" -> ("summary", 3)
            - "/summarizer help" -> ("help", None)
        """
        message_body = message_body.strip()
        
        # Check if message starts with bot command
        pattern = rf'^/{self.bot_name}\s+(.+)$'
        match = re.match(pattern, message_body, re.IGNORECASE)
        
        if not match:
            return None
        
        command_text = match.group(1).strip()
        
        # Check for help command
        if command_text.lower() == 'help':
            return ('help', None)
        
        # Check for summary command with hours
        hours_pattern = r'^(\d+)\s*hr?$'
        hours_match = re.match(hours_pattern, command_text, re.IGNORECASE)
        
        if hours_match:
            hours = int(hours_match.group(1))
            return ('summary', hours)
        
        # Unknown command
        return ('unknown', None)
    
    def handle_message(
        self,
        message_sid: str,
        from_number: str,
        to_number: str,
        body: str,
        timestamp: datetime = None
    ):
        """
        Handle incoming message.
        
        - Save message to database
        - Check if it's a command
        - Execute command if applicable
        """
        # Save message to database
        self.db.save_message(
            message_sid=message_sid,
            from_number=from_number,
            to_number=to_number,
            body=body,
            timestamp=timestamp or datetime.utcnow()
        )
        
        # Check if message is a command
        parsed = self.parse_command(body)
        
        if parsed is None:
            # Not a command, just store it
            return
        
        command, hours = parsed
        
        # Execute command
        if command == 'help':
            self.whatsapp.send_help_message(from_number)
        
        elif command == 'summary':
            self.handle_summary_command(from_number, hours)
        
        elif command == 'unknown':
            error_msg = (
                f"Unknown command. Use '/{self.bot_name} help' for usage information."
            )
            self.whatsapp.send_error_message(from_number, error_msg)
    
    def handle_summary_command(self, from_number: str, hours: int):
        """Handle summary command - works for both individual and group chats."""
        try:
            # Validate hours
            if hours <= 0:
                self.whatsapp.send_error_message(
                    from_number,
                    "Hours must be a positive number."
                )
                return
            
            if hours > 168:  # 1 week
                self.whatsapp.send_error_message(
                    from_number,
                    "Please request a summary for 168 hours (1 week) or less."
                )
                return
            
            # Get messages from database
            # For groups, from_number will be the group ID
            # For individual chats, it will be the user's number
            messages = self.db.get_messages_since(hours=hours, from_number=from_number)
            
            if not messages:
                self.whatsapp.send_message(
                    from_number,
                    f"No messages found in the last {hours} hour(s)."
                )
                return
            
            # Format messages for LLM
            formatted_messages = self._format_messages_for_llm(messages)
            
            # Generate summary
            summary = self.llm.summarize_messages(formatted_messages)
            
            # Send summary back to the chat (group or individual)
            self.whatsapp.send_summary(from_number, summary, hours)
            
        except Exception as e:
            print(f"Error handling summary command: {e}")
            self.whatsapp.send_error_message(
                from_number,
                f"Failed to generate summary: {str(e)}"
            )
    
    def generate_daily_summary(self, target_number: str):
        """
        Generate and send daily summary for a specific number.
        
        Args:
            target_number: WhatsApp number to send summary to
        """
        try:
            hours = Config.DEFAULT_SUMMARY_HOURS
            
            # Get messages from the last 24 hours
            messages = self.db.get_messages_since(hours=hours, from_number=target_number)
            
            if not messages:
                print(f"No messages to summarize for {target_number}")
                return
            
            # Format messages for LLM
            formatted_messages = self._format_messages_for_llm(messages)
            
            # Generate summary
            summary = self.llm.summarize_messages(formatted_messages)
            
            # Send daily summary
            self.whatsapp.send_daily_summary(target_number, summary)
            
            print(f"Daily summary sent to {target_number}")
            
        except Exception as e:
            print(f"Error generating daily summary for {target_number}: {e}")
            self.whatsapp.send_error_message(
                target_number,
                f"Failed to generate daily summary: {str(e)}"
            )
    
    def _format_messages_for_llm(self, messages: list[Message]) -> list[dict]:
        """Format database messages for LLM processing."""
        formatted = []
        for msg in messages:
            formatted.append({
                'timestamp': msg.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'from': msg.from_number,
                'body': msg.body
            })
        return formatted
