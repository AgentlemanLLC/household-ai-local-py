from flask import Flask, render_template, request, jsonify, session
from simple_assistant import SimpleAssistant
from user_manager import UserManager
from multi_user_memory import MultiUserMemory
import secrets
from datetime import datetime, timedelta
from household_automation import HouseholdAutomation
from meal_planner import MealPlanner
from meal_plan_builder import MealPlanBuilder
from goal_tracker import GoalTracker, ProductivityAnalytics
from recipe_manager import RecipeManager
from feedback_manager import FeedbackManager
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)

user_manager = UserManager()
assistants = {}

@app.route('/static/sw.js')
def serve_sw():
    """Serve service worker with correct scope"""
    from flask import send_from_directory, make_response
    response = make_response(send_from_directory('static', 'sw.js'))
    response.headers['Content-Type'] = 'application/javascript'
    response.headers['Service-Worker-Allowed'] = '/'
    return response

@app.route('/')
def index():
    users = user_manager.list_users()
    return render_template('index.html', users=users)

@app.route('/dashboard/<user_id>')
def dashboard(user_id):
    user_info = user_manager.get_user(user_id)
    if not user_info:
        return "User not found", 404
    return render_template('dashboard.html', user_id=user_id, user_info=user_info)

@app.route('/chat/<user_id>', methods=['POST'])
def chat(user_id):
    data = request.json
    message = data.get('message')
    
    if user_id not in assistants:
        assistants[user_id] = SimpleAssistant(user_id)
    
    response = assistants[user_id].chat(message)
    return jsonify({'response': response})

@app.route('/api/tasks/<user_id>', methods=['GET'])
def get_tasks(user_id):
    if user_id not in assistants:
        assistants[user_id] = SimpleAssistant(user_id)
    
    memory = assistants[user_id].memory
    personal = memory.get_personal_tasks()
    shared = memory.get_shared_tasks()
    
    return jsonify({
        'personal': personal,
        'shared': shared
    })

@app.route('/api/shopping', methods=['GET'])
def get_shopping():
    # Use any user's memory to get shared shopping list
    users = user_manager.list_users()
    if users:
        memory = MultiUserMemory(users[0])
        items = memory.get_shopping_list()
        return jsonify({'items': items})
    return jsonify({'items': []})

@app.route('/api/summary/<user_id>', methods=['GET'])
def get_summary(user_id):
    if user_id not in assistants:
        assistants[user_id] = SimpleAssistant(user_id)
    
    summary = assistants[user_id].get_summary()
    return jsonify({'summary': summary})

@app.route('/api/synergies', methods=['GET'])
def get_synergies():
    from collaboration_engine import CollaborationEngine
    engine = CollaborationEngine()
    
    summary = engine.get_household_summary()
    suggestions = engine.get_coordination_suggestions()
    
    return jsonify({
        'synergies': summary['synergies'],
        'suggestions': suggestions,
        'shopping_consolidated': summary['shopping_list']
    })

@app.route('/api/shopping/mark-bought/<item_id>', methods=['POST'])
def mark_shopping_bought(item_id):
    users = user_manager.list_users()
    if users:
        memory = MultiUserMemory(users[0])
        success = memory.mark_shopping_item_bought(item_id)
        return jsonify({'success': success})
    return jsonify({'success': False})

@app.route('/api/task/complete', methods=['POST'])
def complete_task():
    data = request.json
    user_id = data.get('user_id')
    task_id = data.get('task_id')
    task_type = data.get('task_type', 'personal')
    
    if user_id not in assistants:
        assistants[user_id] = SimpleAssistant(user_id)
    
    memory = assistants[user_id].memory
    
    if task_type == 'personal':
        success = memory.complete_personal_task(task_id)
    else:
        success = memory.complete_shared_task(task_id)
    
    return jsonify({'success': success})

@app.route('/api/notifications/<user_id>', methods=['GET'])
def get_notifications(user_id):
    """Get pending notifications for user"""
    notifications = []
    
    if automation:
        assistant = automation.assistants.get(user_id)
        if assistant:
            memory = assistant.memory
            tasks = memory.get_personal_tasks()
            
            # Check for urgent tasks
            urgent = [t for t in tasks if t['metadata']['priority'] == 'high']
            if len(urgent) >= 3:
                notifications.append({
                    'type': 'warning',
                    'message': f'You have {len(urgent)} high-priority tasks!'
                })
            
            # Check for overdue tasks
            # Add more notification logic here
    
    return jsonify({'notifications': notifications})

@app.route('/api/calendar/<user_id>', methods=['GET'])
def get_calendar(user_id):
    if user_id not in assistants:
        assistants[user_id] = SimpleAssistant(user_id)
    
    calendar = assistants[user_id].calendar
    events = calendar.get_today_events()
    
    formatted_events = [calendar.format_event(e) for e in events]
    
    return jsonify({'events': formatted_events})

@app.route('/api/meal-plan', methods=['GET'])
@app.route('/api/meal-plan/current', methods=['GET'])
def get_meal_plan():
    """Get current week's meal plan"""
    planner = MealPlanner()
    plan = planner.get_current_meal_plan()
    
    if plan:
        formatted = planner.format_meal_plan(plan)
    else:
        formatted = None
    
    return jsonify({
        'plan': plan,
        'meal_plan': formatted,
        'has_plan': plan is not None
    })

@app.route('/api/meal-plan/info', methods=['GET'])
def get_meal_plan_info():
    """Get household dietary info for meal planning"""
    planner = MealPlanner()
    
    return jsonify({
        'dietary_restrictions': planner.get_dietary_restrictions(),
        'interests': planner.get_household_interests()
    })

@app.route('/api/meal-plan/generate', methods=['POST'])
def generate_meal_plan():
    data = request.json
    days = data.get('days', 7)
    use_saved = data.get('use_saved_recipes', True)
    
    if use_saved:
        # Use recipe database
        builder = MealPlanBuilder()
        plan_data = builder.build_weekly_plan(days, include_restaurants=1)
        meal_plan = builder.format_plan_for_display(plan_data)
        
        # Save the plan
        from meal_planner import MealPlanner
        planner = MealPlanner()
        week_start = datetime.now().strftime('%Y-%m-%d')
        planner.save_meal_plan(meal_plan, week_start)
    else:
        # Use AI to generate new recipes (old method)
        user_id = data.get('user_id')
        if user_id not in assistants:
            assistants[user_id] = SimpleAssistant(user_id)
        
        planner = MealPlanner()
        prompt = planner.generate_meal_plan_prompt(days, include_restaurants=True, use_saved_recipes=True)
        meal_plan = assistants[user_id].chat(prompt)
        
        week_start = datetime.now().strftime('%Y-%m-%d')
        planner.save_meal_plan(meal_plan, week_start)
    
    return jsonify({'meal_plan': meal_plan})

@app.route('/api/meal-plan/save', methods=['POST'])
def save_meal_plan():
    """Save a meal plan"""
    data = request.json
    plan_data = data.get('plan')
    week_start = data.get('week_start')
    
    if not plan_data or not week_start:
        return jsonify({'success': False, 'error': 'Missing plan or week_start'}), 400
    
    planner = MealPlanner()
    plan_id = planner.save_meal_plan(plan_data, week_start)
    
    return jsonify({
        'success': plan_id is not None,
        'plan_id': plan_id
    })

@app.route('/api/meal-plan/add-to-shopping', methods=['POST'])
def add_meal_ingredients_to_shopping():
    """Add meal plan ingredients to shopping list"""
    planner = MealPlanner()
    plan = planner.get_current_meal_plan()
    
    if not plan:
        return jsonify({
            'success': False,
            'error': 'No meal plan found',
            'items_added': []
        })
    
    added_items = planner.add_meal_plan_to_shopping(str(plan))
    
    return jsonify({
        'success': True,
        'items_added': added_items,
        'count': len(added_items)
    })

# Goal Tracking API
@app.route('/api/goals/<user_id>', methods=['GET'])
def get_goals(user_id):
    """Get all active goals for a user"""
    tracker = GoalTracker(user_id)
    goals = tracker.get_active_goals()
    summary = tracker.get_weekly_summary()
    
    return jsonify({
        'goals': goals,
        'summary': summary
    })

@app.route('/api/goals/<user_id>/add', methods=['POST'])
def add_goal(user_id):
    """Add a new goal"""
    data = request.json
    tracker = GoalTracker(user_id)
    
    goal_id = tracker.add_goal(
        goal_name=data.get('goal_name'),
        goal_type=data.get('goal_type', 'habit'),
        target_value=data.get('target_value', 1),
        target_unit=data.get('target_unit', 'times'),
        deadline=data.get('deadline'),
        frequency=data.get('frequency', 'weekly')
    )
    
    return jsonify({
        'success': True,
        'goal_id': goal_id
    })

@app.route('/api/goals/<user_id>/progress', methods=['POST'])
def log_goal_progress(user_id):
    """Log progress toward a goal"""
    data = request.json
    tracker = GoalTracker(user_id)
    
    success = tracker.log_progress(
        goal_id=data.get('goal_id'),
        value=data.get('value', 1),
        note=data.get('note', '')
    )
    
    return jsonify({'success': success})

@app.route('/api/goals/<user_id>/progress/<goal_id>', methods=['GET'])
def get_goal_progress(user_id, goal_id):
    """Get progress for a specific goal"""
    tracker = GoalTracker(user_id)
    progress = tracker.get_goal_progress(goal_id)
    
    return jsonify({'progress': progress})

@app.route('/api/analytics/<user_id>', methods=['GET'])
def get_analytics(user_id):
    """Get productivity analytics for a user"""
    analytics = ProductivityAnalytics(user_id)
    insights = analytics.get_productivity_insights()
    
    return jsonify(insights)

# Recipe Management API
@app.route('/api/recipes', methods=['GET'])
def get_recipes():
    manager = RecipeManager()
    
    # Get filter parameters
    query = request.args.get('query')
    category = request.args.get('category')
    tag = request.args.get('tag')
    
    if query or category or tag:
        recipes = manager.search_recipes(
            query=query,
            category=category,
            tags=[tag] if tag else None
        )
    else:
        recipes = manager.get_all_recipes()
    
    return jsonify({'recipes': recipes})

@app.route('/api/recipes/<recipe_id>', methods=['GET'])
def get_recipe(recipe_id):
    manager = RecipeManager()
    recipe = manager.get_recipe(recipe_id)
    
    if recipe:
        return jsonify({'recipe': recipe})
    return jsonify({'error': 'Recipe not found'}), 404

@app.route('/api/recipes/add', methods=['POST'])
def add_recipe():
    data = request.json
    manager = RecipeManager()
    
    recipe_id = manager.add_recipe(
        name=data.get('name'),
        ingredients=data.get('ingredients', []),
        instructions=data.get('instructions'),
        cook_time=data.get('cook_time'),
        prep_time=data.get('prep_time'),
        servings=data.get('servings'),
        tags=data.get('tags', []),
        category=data.get('category', 'other'),
        difficulty=data.get('difficulty', 'medium'),
        added_by=data.get('added_by', 'user')
    )
    
    return jsonify({'success': bool(recipe_id), 'recipe_id': recipe_id})

@app.route('/api/recipes/<recipe_id>/add-to-shopping', methods=['POST'])
def add_recipe_to_shopping(recipe_id):
    manager = RecipeManager()
    items = manager.add_ingredients_to_shopping(recipe_id)
    
    return jsonify({'success': True, 'items_added': items})

@app.route('/api/recipes/<recipe_id>/made-it', methods=['POST'])
def mark_recipe_made(recipe_id):
    manager = RecipeManager()
    success = manager.increment_times_made(recipe_id)
    
    return jsonify({'success': success})

@app.route('/api/recipes/<recipe_id>/note', methods=['POST'])
def add_recipe_note(recipe_id):
    data = request.json
    manager = RecipeManager()
    success = manager.add_recipe_note(recipe_id, data.get('note'))
    
    return jsonify({'success': success})

@app.route('/api/recipes/categories', methods=['GET'])
def get_categories():
    manager = RecipeManager()
    categories = manager.get_categories()
    
    return jsonify({'categories': categories})

@app.route('/api/recipes/tags', methods=['GET'])
def get_tags():
    manager = RecipeManager()
    tags = manager.get_all_tags()
    
    return jsonify({'tags': tags})

# Feedback Management API
@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    manager = FeedbackManager()
    
    filter_type = request.args.get('type')
    filter_status = request.args.get('status')
    
    feedback = manager.get_all_feedback(filter_type, filter_status)
    return jsonify({'feedback': feedback})

@app.route('/api/feedback/submit', methods=['POST'])
def submit_feedback():
    data = request.json
    manager = FeedbackManager()
    
    feedback_id = manager.submit_feedback(
        user_id=data.get('user_id'),
        feedback_type=data.get('type'),
        title=data.get('title'),
        description=data.get('description'),
        priority=data.get('priority', 'medium')
    )
    
    return jsonify({'success': bool(feedback_id), 'feedback_id': feedback_id})

@app.route('/api/feedback/<feedback_id>/vote', methods=['POST'])
def vote_feedback(feedback_id):
    data = request.json
    manager = FeedbackManager()
    
    success = manager.vote_feedback(feedback_id, data.get('user_id'))
    return jsonify({'success': success})

@app.route('/api/feedback/<feedback_id>/comment', methods=['POST'])
def comment_feedback(feedback_id):
    data = request.json
    manager = FeedbackManager()
    
    success = manager.add_comment(
        feedback_id,
        data.get('user_id'),
        data.get('comment')
    )
    return jsonify({'success': success})

@app.route('/api/feedback/<feedback_id>/status', methods=['POST'])
def update_feedback_status(feedback_id):
    data = request.json
    manager = FeedbackManager()
    
    success = manager.update_status(feedback_id, data.get('status'))
    return jsonify({'success': success})

@app.route('/api/feedback/stats', methods=['GET'])
def get_feedback_stats():
    manager = FeedbackManager()
    stats = manager.get_stats()
    
    return jsonify({'stats': stats})

@app.route('/api/feedback/export', methods=['GET'])
def export_feedback():
    """Export feedback as markdown for AI tools"""
    manager = FeedbackManager()
    all_feedback = manager.get_all_feedback()
    
    # Sort by votes and priority
    sorted_feedback = sorted(
        all_feedback,
        key=lambda x: (
            -x.get('votes', 0),
            {'high': 3, 'medium': 2, 'low': 1}.get(x.get('priority', 'medium'), 2)
        ),
        reverse=True
    )
    
    markdown = "# Household AI - Feedback & Feature Requests\n\n"
    markdown += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    
    # Group by status
    statuses = {
        'new': '## 🆕 New Requests\n\n',
        'planned': '## 📅 Planned\n\n',
        'in_progress': '## 🚧 In Progress\n\n',
        'completed': '## ✅ Completed\n\n'
    }
    
    grouped = {status: [] for status in statuses.keys()}
    
    for item in sorted_feedback:
        status = item.get('status', 'new')
        if status in grouped:
            grouped[status].append(item)
    
    for status, header in statuses.items():
        if grouped[status]:
            markdown += header
            for item in grouped[status]:
                type_emoji = {
                    'feature': '🚀',
                    'bug': '🐛',
                    'improvement': '✨',
                    'question': '❓'
                }.get(item['type'], '📝')
                
                markdown += f"### {type_emoji} {item['title']}\n\n"
                markdown += f"**Type:** {item['type'].title()} | "
                markdown += f"**Priority:** {item['priority'].upper()} | "
                markdown += f"**Votes:** 👍 {item.get('votes', 0)}\n\n"
                markdown += f"**Description:** {item['description']}\n\n"
                markdown += f"**Submitted by:** {item['submitted_by']} on {item['created_at'][:10]}\n\n"
                
                if item.get('comments'):
                    markdown += "**Comments:**\n"
                    for comment in item['comments']:
                        markdown += f"- {comment['user']}: {comment['comment']}\n"
                    markdown += "\n"
                
                markdown += "---\n\n"
    
    return markdown, 200, {'Content-Type': 'text/markdown; charset=utf-8'}

# Global automation instance
automation = None

def start_automation():
    global automation
    automation = HouseholdAutomation()
    automation.start()

if __name__ == '__main__':
    import ssl
    
    print("🌐 Starting Household AI at https://household-ai.local:5000")
    print(f"Available users: {', '.join(user_manager.list_users())}")
    
    # Start automation in background thread
    automation_thread = threading.Thread(target=start_automation, daemon=True)
    automation_thread.start()
    
    print("\n🤖 Automation system started in background")
    
    # Create SSL context
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('cert.pem', 'key.pem')
    
    print("\n🔒 Running with HTTPS (required for PWA install)")
    print("On your phone: https://192.168.0.179:5000")
    print("⚠️  Accept the security warning (self-signed certificate)\n")
    
    app.run(host='0.0.0.0', port=5000, ssl_context=context, debug=False)