from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import pickle
from datetime import datetime, timedelta
from pathlib import Path

SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

class CalendarManager:
    def __init__(self, user_id):
        self.user_id = user_id
        self.token_file = f'user_data/{user_id}/calendar_token.pickle'
        self.service = self._get_calendar_service()
    
    def _get_calendar_service(self):
        """Authenticate and create calendar service"""
        creds = None
        
        # Check if we have saved credentials
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    print("❌ credentials.json not found!")
                    print("Please download from Google Cloud Console")
                    return None
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for future use
            Path(self.token_file).parent.mkdir(parents=True, exist_ok=True)
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        return build('calendar', 'v3', credentials=creds)
    
    def get_today_events(self):
        """Get today's calendar events"""
        if not self.service:
            return []
        
        try:
            # Get start and end of today
            now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            end = now + timedelta(days=1)
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now.isoformat() + 'Z',
                timeMax=end.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            return events_result.get('items', [])
        except Exception as e:
            print(f"Error fetching calendar: {e}")
            return []
    
    def get_upcoming_events(self, days=7):
        """Get events for the next N days"""
        if not self.service:
            return []
        
        try:
            now = datetime.utcnow().isoformat() + 'Z'
            end = (datetime.utcnow() + timedelta(days=days)).isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end,
                maxResults=20,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            return events_result.get('items', [])
        except Exception as e:
            print(f"Error fetching calendar: {e}")
            return []
    
    def format_event(self, event):
        """Format event for display"""
        start = event['start'].get('dateTime', event['start'].get('date'))
        
        # Parse datetime
        if 'T' in start:
            dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
            time_str = dt.strftime('%I:%M %p')
        else:
            time_str = 'All day'
        
        return {
            'summary': event.get('summary', 'No title'),
            'time': time_str,
            'start': start,
            'location': event.get('location', ''),
            'description': event.get('description', '')
        }
    
    def get_free_time_today(self):
        """Calculate free time blocks today"""
        events = self.get_today_events()
        
        if not events:
            return "Your calendar is clear today!"
        
        # Simple free time calculation
        busy_blocks = []
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            end = event['end'].get('dateTime', event['end'].get('date'))
            
            if 'T' in start:  # Not all-day event
                busy_blocks.append({
                    'start': datetime.fromisoformat(start.replace('Z', '+00:00')),
                    'end': datetime.fromisoformat(end.replace('Z', '+00:00'))
                })
        
        return busy_blocks


# Test calendar
if __name__ == "__main__":
    print("Testing Calendar Manager")
    print("=" * 60)
    
    # This will prompt you to authenticate in browser
    print("\nAuthenticating with Google Calendar...")
    print("A browser window will open - sign in with your Google account")
    
    cal = CalendarManager("william")
    
    if cal.service:
        print("\n✅ Authentication successful!")
        
        print("\n📅 Today's Events:")
        events = cal.get_today_events()
        
        if events:
            for event in events:
                formatted = cal.format_event(event)
                print(f"  • {formatted['time']}: {formatted['summary']}")
        else:
            print("  No events today")
        
        print("\n📆 Upcoming Events (next 7 days):")
        upcoming = cal.get_upcoming_events(7)
        
        if upcoming:
            for event in upcoming[:5]:
                formatted = cal.format_event(event)
                print(f"  • {formatted['time']}: {formatted['summary']}")
        else:
            print("  No upcoming events")
    else:
        print("\n❌ Calendar authentication failed")