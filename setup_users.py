from user_manager import UserManager

def setup():
    manager = UserManager()
    
    print("🏠 Household AI Setup")
    print("=" * 50)
    
    # User 1
    print("\n👤 User 1 Setup")
    name1 = input("First name: ")
    interests1 = input("Interests (comma separated): ").split(',')
    dietary1 = input("Dietary restrictions (comma separated, or press Enter): ").split(',')
    
    user1_id = manager.add_user(
        username=name1.lower(),
        display_name=name1,
        preferences={
            "work_hours": {"start": "09:00", "end": "17:00"},
            "dietary_restrictions": [d.strip() for d in dietary1 if d.strip()],
            "interests": [i.strip() for i in interests1 if i.strip()]
        }
    )
    
    # User 2
    print("\n👤 User 2 Setup")
    name2 = input("First name: ")
    interests2 = input("Interests (comma separated): ").split(',')
    dietary2 = input("Dietary restrictions (comma separated, or press Enter): ").split(',')
    
    user2_id = manager.add_user(
        username=name2.lower(),
        display_name=name2,
        preferences={
            "work_hours": {"start": "09:00", "end": "17:00"},
            "dietary_restrictions": [d.strip() for d in dietary2 if d.strip()],
            "interests": [i.strip() for i in interests2 if i.strip()]
        }
    )
    
    print("\n✅ Setup complete!")
    print(f"Users created: {user1_id}, {user2_id}")
    print(f"\nTest with: python simple_assistant.py {user1_id}")

if __name__ == "__main__":
    setup()