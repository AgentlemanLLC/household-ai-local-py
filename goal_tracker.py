from multi_user_memory import MultiUserMemory
from user_manager import UserManager
from datetime import datetime, timedelta
import json

class GoalTracker:
    def __init__(self, user_id):
        self.user_id = user_id
        self.memory = MultiUserMemory(user_id)
        self.user_manager = UserManager()
    
    def add_goal(self, goal_name, goal_type, target_value, target_unit, deadline=None, frequency="daily"):
        """
        Add a new goal
        
        goal_type: 'habit' (recurring), 'milestone' (one-time), 'numeric' (trackable number)
        target_value: Number to reach (e.g., 3 for "run 3x per week")
        target_unit: What we're counting (e.g., "times", "minutes", "pages")
        frequency: 'daily', 'weekly', 'monthly'
        """
        goal_id = f"{self.user_id}_goal_{int(datetime.now().timestamp() * 1000)}"
        
        metadata = {
            "user_id": self.user_id,
            "goal_name": goal_name,
            "goal_type": goal_type,
            "target_value": target_value,
            "target_unit": target_unit,
            "frequency": frequency,
            "deadline": deadline or "none",
            "status": "active",
            "created_at": datetime.now().isoformat(),
            "current_value": 0,
            "last_updated": datetime.now().isoformat()
        }
        
        self.memory.personal_goals.add(
            documents=[goal_name],
            metadatas=[metadata],
            ids=[goal_id]
        )
        
        return goal_id
    
    def log_progress(self, goal_id, value=1, note=""):
        """Log progress toward a goal"""
        try:
            goal = self.memory.personal_goals.get(ids=[goal_id])
            
            if goal and goal.get('ids'):
                metadata = goal['metadatas'][0]
                
                # Update current value
                metadata['current_value'] = metadata.get('current_value', 0) + value
                metadata['last_updated'] = datetime.now().isoformat()
                
                # Add to progress history (stored in notes)
                progress_note = f"Progress on {metadata['goal_name']}: +{value} {metadata['target_unit']} - {note}"
                self.memory.add_note(progress_note, tags=['goal_progress', goal_id])
                
                # Check if goal is completed
                if metadata['current_value'] >= metadata['target_value']:
                    metadata['status'] = 'completed'
                    metadata['completed_at'] = datetime.now().isoformat()
                
                self.memory.personal_goals.update(
                    ids=[goal_id],
                    metadatas=[metadata]
                )
                
                return True
        except Exception as e:
            print(f"Error logging progress: {e}")
        
        return False
    
    def get_active_goals(self):
        """Get all active goals"""
        try:
            results = self.memory.personal_goals.get()
            goals = []
            
            if results and results.get('ids'):
                for i, goal_id in enumerate(results['ids']):
                    if results['metadatas'][i]['status'] == 'active':
                        goals.append({
                            'id': goal_id,
                            'name': results['documents'][i],
                            'metadata': results['metadatas'][i]
                        })
            
            return goals
        except Exception as e:
            print(f"Error getting goals: {e}")
            return []
    
    def get_goal_progress(self, goal_id):
        """Get progress percentage for a goal"""
        try:
            goal = self.memory.personal_goals.get(ids=[goal_id])
            
            if goal and goal.get('ids'):
                metadata = goal['metadatas'][0]
                current = metadata.get('current_value', 0)
                target = metadata.get('target_value', 1)
                
                percentage = (current / target) * 100 if target > 0 else 0
                
                return {
                    'current': current,
                    'target': target,
                    'percentage': min(percentage, 100),
                    'unit': metadata.get('target_unit', ''),
                    'status': metadata.get('status', 'active')
                }
        except Exception as e:
            print(f"Error getting progress: {e}")
        
        return None
    
    def get_weekly_summary(self):
        """Get summary of goal progress this week"""
        goals = self.get_active_goals()
        
        summary = {
            'total_goals': len(goals),
            'on_track': 0,
            'behind': 0,
            'completed': 0,
            'goals': []
        }
        
        for goal in goals:
            progress = self.get_goal_progress(goal['id'])
            
            if progress:
                goal_summary = {
                    'name': goal['name'],
                    'progress': progress['percentage'],
                    'current': progress['current'],
                    'target': progress['target'],
                    'unit': progress['unit']
                }
                
                if progress['percentage'] >= 100:
                    summary['completed'] += 1
                    goal_summary['status'] = 'completed'
                elif progress['percentage'] >= 50:
                    summary['on_track'] += 1
                    goal_summary['status'] = 'on_track'
                else:
                    summary['behind'] += 1
                    goal_summary['status'] = 'behind'
                
                summary['goals'].append(goal_summary)
        
        return summary


# Analytics Module
class ProductivityAnalytics:
    def __init__(self, user_id):
        self.user_id = user_id
        self.memory = MultiUserMemory(user_id)
    
    def get_task_completion_rate(self, days=7):
        """Calculate task completion rate over last N days"""
        try:
            all_tasks = self.memory.personal_tasks.get()
            
            if not all_tasks or not all_tasks.get('ids'):
                return 0
            
            cutoff_date = datetime.now() - timedelta(days=days)
            completed_count = 0
            total_count = 0
            
            for i, metadata in enumerate(all_tasks['metadatas']):
                created = datetime.fromisoformat(metadata['created_at'])
                
                if created >= cutoff_date:
                    total_count += 1
                    if metadata['status'] == 'completed':
                        completed_count += 1
            
            return (completed_count / total_count * 100) if total_count > 0 else 0
        except Exception as e:
            print(f"Error calculating completion rate: {e}")
            return 0
    
    def get_productivity_insights(self):
        """Generate productivity insights"""
        completion_rate = self.get_task_completion_rate(7)
        pending_tasks = self.memory.get_personal_tasks(status='pending')
        completed_tasks = self.memory.get_personal_tasks(status='completed')
        
        insights = {
            'completion_rate': completion_rate,
            'pending_count': len(pending_tasks),
            'completed_count': len(completed_tasks),
            'high_priority_pending': len([t for t in pending_tasks if t['metadata']['priority'] == 'high']),
            'suggestions': []
        }
        
        # Generate suggestions
        if completion_rate < 50:
            insights['suggestions'].append("Your completion rate is low. Consider breaking tasks into smaller chunks.")
        
        if insights['high_priority_pending'] > 3:
            insights['suggestions'].append(f"You have {insights['high_priority_pending']} high-priority tasks. Focus on these first!")
        
        if completion_rate > 80:
            insights['suggestions'].append("Great job! You're very productive this week!")
        
        return insights


# Test
if __name__ == "__main__":
    print("Testing Goal Tracker & Analytics")
    print("=" * 60)
    
    tracker = GoalTracker("william")
    
    # Add a test goal
    goal_id = tracker.add_goal(
        goal_name="Exercise 3 times per week",
        goal_type="habit",
        target_value=3,
        target_unit="workouts",
        frequency="weekly"
    )
    
    print(f"\n✓ Added goal: {goal_id}")
    
    # Log some progress
    tracker.log_progress(goal_id, value=1, note="Morning run")
    tracker.log_progress(goal_id, value=1, note="Gym session")
    
    print("✓ Logged progress")
    
    # Get progress
    progress = tracker.get_goal_progress(goal_id)
    print(f"\nProgress: {progress['current']}/{progress['target']} {progress['unit']} ({progress['percentage']:.1f}%)")
    
    # Get weekly summary
    summary = tracker.get_weekly_summary()
    print(f"\nWeekly Summary:")
    print(f"  Total goals: {summary['total_goals']}")
    print(f"  On track: {summary['on_track']}")
    print(f"  Behind: {summary['behind']}")
    
    # Test analytics
    print("\n" + "=" * 60)
    analytics = ProductivityAnalytics("william")
    insights = analytics.get_productivity_insights()
    
    print("\nProductivity Insights:")
    print(f"  Completion rate: {insights['completion_rate']:.1f}%")
    print(f"  Pending tasks: {insights['pending_count']}")
    print(f"  Completed tasks: {insights['completed_count']}")
    
    if insights['suggestions']:
        print("\n  Suggestions:")
        for suggestion in insights['suggestions']:
            print(f"    • {suggestion}")
    
    print("\n✓ Goal tracking & analytics ready!")