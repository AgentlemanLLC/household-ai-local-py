import os
from datetime import datetime
from dotenv import load_dotenv
from user_manager import UserManager
from multi_user_memory import MultiUserMemory
import json
import re
from calendar_manager import CalendarManager
from meal_planner import MealPlanner

load_dotenv()

class SimpleAssistant:
    def __init__(self, user_id):
        self.user_id = user_id
        self.user_manager = UserManager()
        self.user_info = self.user_manager.get_user(user_id)
        self.memory = MultiUserMemory(user_id)
        self.calendar = CalendarManager(user_id)
        self.meal_planner = MealPlanner()
        self.conversation_history = []
        
        # Detect which API to use - PRIORITIZE OPENAI
        self.api_type = None
        
        if os.getenv('OPENAI_API_KEY'):
            from openai import OpenAI
            self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            self.api_type = 'openai'
            print("✓ Using OpenAI API")
            
        elif os.getenv('ANTHROPIC_API_KEY'):
            from anthropic import Anthropic
            self.client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
            self.api_type = 'anthropic'
            print("✓ Using Anthropic API")
            
        elif os.getenv('GOOGLE_API_KEY'):
            from google import genai
            self.client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))
            self.api_type = 'gemini'
            print("✓ Using Google Gemini API")
        
        self.system_prompt = f"""You are a helpful personal assistant for {self.user_info['display_name']}.

You can help manage tasks and household coordination at ANY time of day.

CAPABILITIES:
1. PERSONAL TASKS - Private tasks only {self.user_info['display_name']} sees
2. SHARED TASKS - Household tasks both users see  
3. SHOPPING LIST - Shared grocery/shopping items
4. NOTES - Personal notes and reminders
5. MEAL PLANNING - Weekly meal plans respecting dietary restrictions

WHEN USER WANTS TO ADD/MANAGE ITEMS, ALWAYS USE JSON ACTIONS:

Add personal task: {{"action": "add_personal_task", "description": "...", "priority": "high/medium/low", "due_date": "YYYY-MM-DD or null"}}
Add shared task: {{"action": "add_shared_task", "description": "...", "assigned_to": "anyone", "priority": "medium"}}
Add shopping item: {{"action": "add_shopping", "item": "...", "quantity": 1, "category": "general"}}
Show tasks: {{"action": "show_tasks"}}
Show shopping: {{"action": "show_shopping"}}
Complete task: {{"action": "complete_task", "task_type": "personal", "task_number": 1}}
Generate meal plan: {{"action": "generate_meal_plan", "days": 7}}
Show meal plan: {{"action": "show_meal_plan"}}
Add meal ingredients to shopping: {{"action": "add_meal_ingredients"}}

IMPORTANT: When user says "add task", "add to shopping", etc., ALWAYS generate the JSON action immediately. Don't ask for permission or mention time of day.

User info (for reference only, not restrictions):
- Interests: {', '.join(self.user_info['preferences']['interests'])}
- Dietary restrictions: {', '.join(self.user_info['preferences']['dietary_restrictions']) or 'None'}

Respond with the JSON action AND a friendly confirmation message."""
    
    def chat(self, message):
        # Get context
        context = self._build_context()
        full_message = f"{context}\n\nUser: {message}"
        
        # Get AI response
        if self.api_type == 'openai':
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": full_message}
                ]
            )
            ai_response = response.choices[0].message.content
        
        elif self.api_type == 'anthropic':
            response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": full_message}
                ],
                system=self.system_prompt
            )
            ai_response = response.content[0].text
            
        elif self.api_type == 'gemini':
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=f"{self.system_prompt}\n\n{full_message}"
            )
            ai_response = response.text
        else:
            return "No API configured. Please add an API key to .env"
        
        # Handle any actions in the response
        action_result = self._handle_actions(ai_response)
        
        # If action was performed, append result to response
        if action_result:
            return ai_response + "\n\n" + action_result
        
        return ai_response
    
    def _build_context(self):
        """Build context from current state"""
        personal_tasks = self.memory.get_personal_tasks()
        shared_tasks = self.memory.get_shared_tasks()
        shopping = self.memory.get_shopping_list()
        
        # Add calendar events
        calendar_events = self.calendar.get_today_events()
        events_summary = f"{len(calendar_events)} calendar events today"
        
        context = f"""Current status for {self.user_info['display_name']}:
- Personal tasks: {len(personal_tasks)} pending
- Shared household tasks: {len(shared_tasks)} pending
- Shopping list items: {len(shopping)} needed
- Calendar: {events_summary}
- Current time: {datetime.now().strftime('%I:%M %p, %A %B %d, %Y')}"""
        
        return context
    
    def _handle_actions(self, response):
        """Parse and execute actions from AI response"""
        try:
            # Look for JSON in the response
            json_match = re.search(r'\{[^}]+\}', response)
            if not json_match:
                return None
            
            action = json.loads(json_match.group())
            action_type = action.get('action')
            
            if action_type == 'add_personal_task':
                task_id = self.memory.add_personal_task(
                    description=action['description'],
                    priority=action.get('priority', 'medium'),
                    due_date=action.get('due_date')
                )
                return f"✓ Personal task added (ID: {task_id[-8:]})"
            
            elif action_type == 'add_shared_task':
                task_id = self.memory.add_shared_task(
                    description=action['description'],
                    assigned_to=action.get('assigned_to', 'anyone'),
                    priority=action.get('priority', 'medium')
                )
                return f"✓ Shared task added (ID: {task_id[-8:]})"
            
            elif action_type == 'add_shopping':
                item_id = self.memory.add_to_shopping_list(
                    item=action['item'],
                    quantity=action.get('quantity', 1),
                    category=action.get('category', 'general')
                )
                return f"✓ Added '{action['item']}' to shopping list"
            
            elif action_type == 'show_tasks':
                return self._format_tasks()
            
            elif action_type == 'show_shopping':
                return self._format_shopping_list()
            
            elif action_type == 'complete_task':
                task_type = action.get('task_type', 'personal')
                task_num = action.get('task_number', 1)
                return self._complete_task(task_type, task_num)
            
            elif action_type == 'generate_meal_plan':
                days = action.get('days', 7)
                return self._generate_meal_plan(days)
            
            elif action_type == 'show_meal_plan':
                return self._show_meal_plan()
            
            elif action_type == 'add_meal_ingredients':
                return self._add_meal_ingredients_to_shopping()
            
        except (json.JSONDecodeError, KeyError, Exception) as e:
            # No valid action found, that's okay
            return None
    
    def _format_tasks(self):
        """Format tasks for display"""
        personal = self.memory.get_personal_tasks()
        shared = self.memory.get_shared_tasks()
        
        output = f"\n📋 YOUR PERSONAL TASKS ({len(personal)}):\n"
        if personal:
            for i, task in enumerate(personal, 1):
                priority = task['metadata']['priority'].upper()
                due = task['metadata'].get('due_date', 'none')
                output += f"{i}. [{priority}] {task['description']}"
                if due != 'none':
                    output += f" (Due: {due})"
                output += "\n"
        else:
            output += "  No personal tasks\n"
        
        output += f"\n🏠 SHARED HOUSEHOLD TASKS ({len(shared)}):\n"
        if shared:
            for i, task in enumerate(shared, 1):
                priority = task['metadata']['priority'].upper()
                assigned = task['metadata'].get('assigned_to', 'anyone')
                created_by = task['metadata'].get('created_by', 'unknown')
                output += f"{i}. [{priority}] {task['description']} (Assigned: {assigned}, Created by: {created_by})\n"
        else:
            output += "  No shared tasks\n"
        
        return output
    
    def _format_shopping_list(self):
        """Format shopping list for display"""
        items = self.memory.get_shopping_list()
        
        if not items:
            return "\n🛒 Shopping list is empty!"
        
        output = f"\n🛒 SHOPPING LIST ({len(items)} items):\n"
        
        # Group by category
        by_category = {}
        for item in items:
            category = item['metadata'].get('category', 'general')
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(item)
        
        for category, cat_items in by_category.items():
            output += f"\n{category.upper()}:\n"
            for item in cat_items:
                qty = item['metadata'].get('quantity', 1)
                added_by = item['metadata'].get('added_by', 'unknown')
                output += f"  • {item['item']} (qty: {qty}) - added by {added_by}\n"
        
        return output
    
    def _complete_task(self, task_type, task_number):
        """Complete a task by its number in the list"""
        if task_type == 'personal':
            tasks = self.memory.get_personal_tasks()
            if 1 <= task_number <= len(tasks):
                task_id = tasks[task_number - 1]['id']
                if self.memory.complete_personal_task(task_id):
                    return f"✓ Completed personal task #{task_number}"
        elif task_type == 'shared':
            tasks = self.memory.get_shared_tasks()
            if 1 <= task_number <= len(tasks):
                task_id = tasks[task_number - 1]['id']
                if self.memory.complete_shared_task(task_id):
                    return f"✓ Completed shared task #{task_number}"
        
        return "❌ Could not complete task - check the task number"
    
    def _generate_meal_plan(self, days=7):
        """Generate a meal plan prompt and info"""
        restrictions = self.meal_planner.get_dietary_restrictions()
        interests = self.meal_planner.get_household_interests()
        
        output = f"\n🍽️ MEAL PLANNING INFO:\n"
        output += f"Household dietary restrictions: {', '.join(restrictions) if restrictions else 'None'}\n"
        output += f"Household interests: {', '.join(interests) if interests else 'General'}\n\n"
        output += f"Here's a suggested {days}-day meal plan considering your household needs:\n"
        
        return output
    
    def _show_meal_plan(self):
        """Show the current meal plan"""
        plan = self.meal_planner.get_current_meal_plan()
        
        if plan:
            return f"\n🍽️ CURRENT MEAL PLAN:\n{plan}"
        else:
            return "\n🍽️ No meal plan for this week yet. Ask me to generate one!"
    
    def _add_meal_ingredients_to_shopping(self):
        """Add meal plan ingredients to shopping list"""
        plan = self.meal_planner.get_current_meal_plan()
        
        if not plan:
            return "❌ No meal plan found. Generate a meal plan first!"
        
        added_items = self.meal_planner.add_meal_plan_to_shopping(str(plan))
        
        if added_items:
            return f"✓ Added {len(added_items)} ingredients to shopping list:\n  • " + "\n  • ".join(added_items)
        else:
            return "No ingredients were extracted from the meal plan."
    
    def get_summary(self):
        """Get a daily summary"""
        personal = self.memory.get_personal_tasks()
        shared = self.memory.get_shared_tasks()
        shopping = self.memory.get_shopping_list()
        
        summary = f"""Good morning, {self.user_info['display_name']}!

📊 Daily Summary:
- {len(personal)} personal tasks pending
- {len(shared)} shared household tasks
- {len(shopping)} items on shopping list

"""
        # Add high priority items
        high_priority = [t for t in personal if t['metadata']['priority'] == 'high']
        if high_priority:
            summary += "⚠️ High priority tasks:\n"
            for task in high_priority[:3]:
                summary += f"  • {task['description']}\n"
        
        return summary


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python simple_assistant.py <username>")
        print("Example: python simple_assistant.py william")
        sys.exit(1)
    
    user_id = sys.argv[1]
    assistant = SimpleAssistant(user_id)
    
    print(f"🤖 Smart Assistant for {assistant.user_info['display_name']} ready!")
    print("\nCommands you can try:")
    print("  • 'Add task: [description]'")
    print("  • 'Add to shopping list: [item]'")
    print("  • 'Show my tasks'")
    print("  • 'Show shopping list'")
    print("  • 'What should I focus on today?'")
    print("\nType 'quit' to exit, 'summary' for daily overview\n")
    
    while True:
        user_input = input("You: ")
        
        if user_input.lower() == 'quit':
            break
        elif user_input.lower() == 'summary':
            print("\n" + assistant.get_summary())
            continue
        
        response = assistant.chat(user_input)
        print(f"\nAssistant: {response}\n")