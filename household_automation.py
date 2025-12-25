from apscheduler.schedulers.background import BackgroundScheduler
from simple_assistant import SimpleAssistant
from collaboration_engine import CollaborationEngine
from user_manager import UserManager
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

class HouseholdAutomation:
    def __init__(self):
        self.user_manager = UserManager()
        self.users = self.user_manager.list_users()
        self.assistants = {
            user_id: SimpleAssistant(user_id)
            for user_id in self.users
        }
        self.collaboration = CollaborationEngine()
        self.scheduler = BackgroundScheduler()
        
        # Email configuration (optional)
        self.email_enabled = bool(os.getenv('SMTP_SERVER'))
        
    def morning_briefing(self):
        """Generate morning briefing for all users"""
        print("\n" + "="*60)
        print(f"🌅 MORNING BRIEFING - {datetime.now().strftime('%A, %B %d, %Y')}")
        print("="*60)
        
        for user_id, assistant in self.assistants.items():
            user_info = self.user_manager.get_user(user_id)
            print(f"\n📱 Briefing for {user_info['display_name']}:")
            print("-" * 40)
            
            summary = assistant.get_summary()
            print(summary)
            
            # Send email if configured
            if self.email_enabled:
                self._send_email(
                    user_id,
                    f"Good Morning {user_info['display_name']}!",
                    summary
                )
        
        # Add household coordination
        print("\n🏠 HOUSEHOLD COORDINATION:")
        print("-" * 40)
        suggestions = self.collaboration.get_coordination_suggestions()
        
        if suggestions:
            for sugg in suggestions:
                print(f"  [{sugg['priority'].upper()}] {sugg['message']}")
        else:
            print("  No coordination needed today")
        
        print("\n" + "="*60 + "\n")
    
    def evening_review(self):
        """Generate evening review for all users"""
        print("\n" + "="*60)
        print(f"🌙 EVENING REVIEW - {datetime.now().strftime('%A, %B %d, %Y')}")
        print("="*60)
        
        for user_id, assistant in self.assistants.items():
            user_info = self.user_manager.get_user(user_id)
            memory = assistant.memory
            
            print(f"\n📱 Review for {user_info['display_name']}:")
            print("-" * 40)
            
            # Get completed tasks
            completed_personal = memory.get_personal_tasks(status='completed')
            completed_shared = memory.get_shared_tasks(status='completed')
            pending_personal = memory.get_personal_tasks(status='pending')
            
            # Filter today's completions
            today = datetime.now().date()
            today_completed = [
                t for t in completed_personal 
                if 'completed_at' in t['metadata'] and 
                datetime.fromisoformat(t['metadata']['completed_at']).date() == today
            ]
            
            print(f"  ✅ Completed today: {len(today_completed)} tasks")
            print(f"  📋 Still pending: {len(pending_personal)} personal tasks")
            
            if today_completed:
                print("\n  Tasks completed:")
                for task in today_completed[:5]:
                    print(f"    • {task['description']}")
            
            # Tomorrow's priorities
            if pending_personal:
                high_priority = [t for t in pending_personal if t['metadata']['priority'] == 'high']
                if high_priority:
                    print(f"\n  ⚠️  {len(high_priority)} high-priority tasks for tomorrow")
        
        print("\n" + "="*60 + "\n")
    
    def hourly_check(self):
        """Hourly check for urgent items"""
        for user_id, assistant in self.assistants.items():
            memory = assistant.memory
            tasks = memory.get_personal_tasks()
            
            # Check for overdue or urgent tasks
            urgent = [t for t in tasks if t['metadata']['priority'] == 'high']
            
            if len(urgent) >= 3:
                user_info = self.user_manager.get_user(user_id)
                print(f"⚠️  {user_info['display_name']} has {len(urgent)} high-priority tasks!")
    
    def shopping_reminder(self):
        """Check if shopping list is getting long"""
        shopping = self.collaboration.consolidate_shopping_list()
        
        if len(shopping) >= 10:
            print(f"\n🛒 Shopping list has {len(shopping)} items - time for a grocery run!")
            
            # Notify all users
            for user_id in self.users:
                user_info = self.user_manager.get_user(user_id)
                print(f"  Notifying {user_info['display_name']}...")
    
    def _send_email(self, user_id, subject, body):
        """Send email notification (optional)"""
        if not self.email_enabled:
            return
        
        try:
            user_info = self.user_manager.get_user(user_id)
            email = user_info['preferences'].get('email')
            
            if not email:
                return
            
            msg = MIMEMultipart()
            msg['From'] = os.getenv('SMTP_FROM')
            msg['To'] = email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(os.getenv('SMTP_SERVER'), int(os.getenv('SMTP_PORT', 587)))
            server.starttls()
            server.login(os.getenv('SMTP_USER'), os.getenv('SMTP_PASSWORD'))
            server.send_message(msg)
            server.quit()
            
            print(f"  ✉️  Email sent to {email}")
        except Exception as e:
            print(f"  ❌ Email failed: {e}")
    
    def start(self):
        """Start the automation scheduler"""
        print("🤖 Household Automation System Starting...")
        print("="*60)
        
        # Schedule routines
        self.scheduler.add_job(
            self.morning_briefing,
            'cron',
            hour=7,
            minute=0,
            id='morning_briefing'
        )
        
        self.scheduler.add_job(
            self.evening_review,
            'cron',
            hour=20,
            minute=0,
            id='evening_review'
        )
        
        self.scheduler.add_job(
            self.hourly_check,
            'interval',
            hours=1,
            id='hourly_check'
        )
        
        self.scheduler.add_job(
            self.shopping_reminder,
            'cron',
            hour=16,
            minute=0,
            id='shopping_reminder'
        )
        
        self.scheduler.start()
        
        print("\n✅ Scheduled Routines:")
        print("  • Morning Briefing: 7:00 AM daily")
        print("  • Evening Review: 8:00 PM daily")
        print("  • Hourly Checks: Every hour")
        print("  • Shopping Reminder: 4:00 PM daily")
        print(f"  • Email Notifications: {'Enabled' if self.email_enabled else 'Disabled'}")
        print("\n🚀 System is running! Press Ctrl+C to stop\n")
        
        # Run morning briefing now for testing
        print("Running initial briefing...")
        self.morning_briefing()


if __name__ == "__main__":
    automation = HouseholdAutomation()
    
    try:
        automation.start()
        
        # Keep running
        import time
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        print("\n👋 Shutting down automation system...")
        automation.scheduler.shutdown()