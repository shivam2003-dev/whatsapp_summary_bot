"""
Scheduler for daily summaries.
"""
import schedule
import time
from datetime import datetime
import threading

from config import Config
from bot_handler import BotCommandHandler


class SummaryScheduler:
    """Schedule daily summaries."""
    
    def __init__(self, bot_handler: BotCommandHandler):
        self.bot_handler = bot_handler
        self.running = False
        self.thread = None
    
    def schedule_daily_summaries(self):
        """Schedule daily summary for configured time."""
        summary_time = Config.DAILY_SUMMARY_TIME
        target_numbers = Config.TARGET_NUMBERS
        
        if not target_numbers:
            print("No target numbers configured for daily summaries")
            return
        
        # Schedule for each target number
        for number in target_numbers:
            schedule.every().day.at(summary_time).do(
                self._send_daily_summary,
                target_number=number
            )
        
        print(f"Scheduled daily summaries at {summary_time} for {len(target_numbers)} number(s)")
    
    def _send_daily_summary(self, target_number: str):
        """Send daily summary to a specific number."""
        try:
            print(f"Sending daily summary to {target_number}")
            self.bot_handler.generate_daily_summary(target_number)
        except Exception as e:
            print(f"Error sending daily summary to {target_number}: {e}")
    
    def start(self):
        """Start the scheduler in a background thread."""
        if self.running:
            print("Scheduler is already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        print("Scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("Scheduler stopped")
    
    def _run_scheduler(self):
        """Run the scheduler loop."""
        while self.running:
            schedule.run_pending()
            time.sleep(1)
