from multi_user_memory import MultiUserMemory
from user_manager import UserManager
from datetime import datetime

class CollaborationEngine:
    def __init__(self):
        self.user_manager = UserManager()
        self.users = self.user_manager.list_users()
        self.memories = {
            user_id: MultiUserMemory(user_id)
            for user_id in self.users
        }
    
    def find_task_synergies(self):
        """Find similar or complementary tasks between users"""
        synergies = []
        
        if len(self.users) < 2:
            return synergies
        
        # Get all users' tasks
        all_tasks = {}
        for user_id in self.users:
            all_tasks[user_id] = self.memories[user_id].get_personal_tasks()
        
        # Compare tasks between users
        user_ids = list(all_tasks.keys())
        for i in range(len(user_ids)):
            for j in range(i + 1, len(user_ids)):
                user1 = user_ids[i]
                user2 = user_ids[j]
                
                tasks1 = all_tasks[user1]
                tasks2 = all_tasks[user2]
                
                for t1 in tasks1:
                    for t2 in tasks2:
                        similarity = self._calculate_similarity(
                            t1['description'].lower(),
                            t2['description'].lower()
                        )
                        
                        if similarity > 0.4:  # Similarity threshold
                            synergies.append({
                                'type': 'similar_tasks',
                                'user1': user1,
                                'user2': user2,
                                'task1': t1['description'],
                                'task2': t2['description'],
                                'similarity': similarity,
                                'suggestion': self._generate_task_suggestion(t1, t2, user1, user2)
                            })
        
        return synergies
    
    def _calculate_similarity(self, text1, text2):
        """Calculate simple word-based similarity"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        # Common location/errand keywords
        location_keywords = {'store', 'shop', 'mall', 'bank', 'post', 'office', 
                           'grocery', 'hardware', 'pharmacy', 'doctor', 'dentist'}
        
        # Check for location overlap
        locations1 = words1 & location_keywords
        locations2 = words2 & location_keywords
        
        if locations1 & locations2:
            return 0.8  # High similarity if same location
        
        # General word overlap
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union) if union else 0.0
    
    def _generate_task_suggestion(self, t1, t2, user1, user2):
        """Generate helpful suggestion for similar tasks"""
        desc1 = t1['description'].lower()
        desc2 = t2['description'].lower()
        
        # Check for location-based tasks
        if any(word in desc1 and word in desc2 for word in ['store', 'shop', 'bank', 'post']):
            return f"Both need to go to similar locations - consider coordinating the trip or one person handling both errands"
        
        # Check for similar activities
        if any(word in desc1 and word in desc2 for word in ['call', 'schedule', 'book']):
            return f"Both have similar administrative tasks - could batch these together"
        
        return f"{user1.title()} and {user2.title()} have similar tasks - consider combining efforts"
    
    def consolidate_shopping_list(self):
        """Get consolidated shopping list with who added what"""
        all_items = {}
        
        for user_id in self.users:
            items = self.memories[user_id].get_shopping_list()
            
            for item in items:
                item_name = item['item'].lower()
                
                if item_name in all_items:
                    # Increase quantity
                    all_items[item_name]['quantity'] += item['metadata'].get('quantity', 1)
                    all_items[item_name]['requested_by'].append(user_id)
                else:
                    all_items[item_name] = {
                        'item': item['item'],
                        'quantity': item['metadata'].get('quantity', 1),
                        'category': item['metadata'].get('category', 'general'),
                        'requested_by': [user_id]
                    }
        
        return list(all_items.values())
    
    def get_household_summary(self):
        """Generate comprehensive household summary"""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'users': {},
            'shared_tasks': [],
            'shopping_list': [],
            'synergies': []
        }
        
        # Get data for each user
        for user_id in self.users:
            memory = self.memories[user_id]
            personal = memory.get_personal_tasks()
            
            summary['users'][user_id] = {
                'personal_tasks': len(personal),
                'high_priority': len([t for t in personal if t['metadata']['priority'] == 'high'])
            }
        
        # Get shared data
        if self.users:
            first_user = self.users[0]
            summary['shared_tasks'] = self.memories[first_user].get_shared_tasks()
            summary['shopping_list'] = self.consolidate_shopping_list()
        
        # Find synergies
        summary['synergies'] = self.find_task_synergies()
        
        return summary
    
    def get_coordination_suggestions(self):
        """Get actionable coordination suggestions"""
        suggestions = []
        
        # Task synergies
        synergies = self.find_task_synergies()
        for synergy in synergies:
            suggestions.append({
                'type': 'task_coordination',
                'priority': 'medium',
                'message': synergy['suggestion'],
                'users': [synergy['user1'], synergy['user2']]
            })
        
        # Shopping list check
        shopping = self.consolidate_shopping_list()
        if len(shopping) > 5:
            suggestions.append({
                'type': 'shopping',
                'priority': 'low',
                'message': f"Shopping list has {len(shopping)} items - might be time for a grocery run",
                'users': self.users
            })
        
        # Shared tasks check
        if self.users:
            shared_tasks = self.memories[self.users[0]].get_shared_tasks()
            unassigned = [t for t in shared_tasks if t['metadata']['assigned_to'] == 'anyone']
            
            if unassigned:
                suggestions.append({
                    'type': 'task_assignment',
                    'priority': 'medium',
                    'message': f"{len(unassigned)} shared tasks need assignment",
                    'users': self.users
                })
        
        return suggestions


# Test the collaboration engine
if __name__ == "__main__":
    print("Testing Collaboration Engine")
    print("=" * 60)
    
    engine = CollaborationEngine()
    
    # Add some test data
    william_memory = engine.memories.get('william')
    candyce_memory = engine.memories.get('candyce')
    
    if william_memory and candyce_memory:
        # Add similar tasks to test synergy detection
        william_memory.add_personal_task("Go to hardware store for supplies", priority="medium")
        candyce_memory.add_personal_task("Pick up items from hardware store", priority="low")
        
        william_memory.add_to_shopping_list("Coffee", quantity=1)
        candyce_memory.add_to_shopping_list("Coffee", quantity=1)
        
        print("\n📊 Household Summary:")
        summary = engine.get_household_summary()
        
        for user_id, data in summary['users'].items():
            print(f"\n{user_id.title()}:")
            print(f"  Personal tasks: {data['personal_tasks']}")
            print(f"  High priority: {data['high_priority']}")
        
        print(f"\n🛒 Shopping List: {len(summary['shopping_list'])} items")
        for item in summary['shopping_list']:
            print(f"  • {item['item']} (qty: {item['quantity']}) - requested by: {', '.join(item['requested_by'])}")
        
        print(f"\n🔄 Synergies Found: {len(summary['synergies'])}")
        for synergy in summary['synergies']:
            print(f"  • {synergy['suggestion']}")
        
        print("\n💡 Coordination Suggestions:")
        suggestions = engine.get_coordination_suggestions()
        for sugg in suggestions:
            print(f"  [{sugg['priority'].upper()}] {sugg['message']}")
    
    print("\n✓ Collaboration engine working!")