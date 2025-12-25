import json
from pathlib import Path
from datetime import datetime

class UserManager:
    def __init__(self, data_dir="./user_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.users_file = self.data_dir / "users.json"
        self.users = self._load_users()
    
    def _load_users(self):
        if self.users_file.exists():
            with open(self.users_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_users(self):
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def add_user(self, username, display_name, preferences=None):
        user_id = username.lower().replace(" ", "_")
        
        self.users[user_id] = {
            "username": username,
            "display_name": display_name,
            "preferences": preferences or {
                "work_hours": {"start": "09:00", "end": "17:00"},
                "dietary_restrictions": [],
                "interests": []
            },
            "created_at": datetime.now().isoformat()
        }
        
        user_dir = self.data_dir / user_id
        user_dir.mkdir(exist_ok=True)
        (user_dir / "memory").mkdir(exist_ok=True)
        
        self._save_users()
        return user_id
    
    def get_user(self, user_id):
        return self.users.get(user_id)
    
    def list_users(self):
        return list(self.users.keys())