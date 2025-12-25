from multi_user_memory import MultiUserMemory
from user_manager import UserManager
from datetime import datetime
import json

class FeedbackManager:
    def __init__(self):
        self.user_manager = UserManager()
        self.users = self.user_manager.list_users()
        
        if self.users:
            # Use shared memory for feedback (both users can see all feedback)
            self.memory = MultiUserMemory(self.users[0])
            self.feedback_collection = self.memory.shared_client.get_or_create_collection("feedback")
        else:
            raise Exception("No users found")
    
    def submit_feedback(self, user_id, feedback_type, title, description, priority="medium"):
        """
        Submit feedback or feature request
        
        feedback_type: 'bug', 'feature', 'improvement', 'question'
        priority: 'low', 'medium', 'high'
        """
        feedback_id = f"feedback_{int(datetime.now().timestamp() * 1000)}"
        
        feedback_data = {
            "title": title,
            "description": description,
            "type": feedback_type,
            "priority": priority,
            "submitted_by": user_id,
            "status": "new",
            "created_at": datetime.now().isoformat(),
            "votes": 0,
            "comments": []
        }
        
        metadata = {
            "type": feedback_type,
            "priority": priority,
            "status": "new",
            "submitted_by": user_id,
            "created_at": datetime.now().isoformat(),
            "votes": 0
        }
        
        try:
            self.feedback_collection.add(
                documents=[json.dumps(feedback_data)],
                metadatas=[metadata],
                ids=[feedback_id]
            )
            return feedback_id
        except Exception as e:
            print(f"Error submitting feedback: {e}")
            return None
    
    def get_all_feedback(self, filter_type=None, filter_status=None):
        """Get all feedback, optionally filtered"""
        try:
            results = self.feedback_collection.get()
            
            feedback_list = []
            if results and results.get('ids'):
                for i, feedback_id in enumerate(results['ids']):
                    feedback_data = json.loads(results['documents'][i])
                    feedback_data['id'] = feedback_id
                    feedback_data['metadata'] = results['metadatas'][i]
                    
                    # Apply filters
                    if filter_type and feedback_data['type'] != filter_type:
                        continue
                    if filter_status and feedback_data['status'] != filter_status:
                        continue
                    
                    feedback_list.append(feedback_data)
            
            # Sort by votes (highest first), then by date (newest first)
            feedback_list.sort(key=lambda x: (-x.get('votes', 0), x.get('created_at', '')), reverse=True)
            
            return feedback_list
        except Exception as e:
            print(f"Error getting feedback: {e}")
            return []
    
    def vote_feedback(self, feedback_id, user_id):
        """Upvote a feedback item"""
        try:
            result = self.feedback_collection.get(ids=[feedback_id])
            
            if result and result.get('ids'):
                feedback_data = json.loads(result['documents'][0])
                metadata = result['metadatas'][0]
                
                # Increment votes
                feedback_data['votes'] = feedback_data.get('votes', 0) + 1
                metadata['votes'] = metadata.get('votes', 0) + 1
                
                self.feedback_collection.update(
                    ids=[feedback_id],
                    documents=[json.dumps(feedback_data)],
                    metadatas=[metadata]
                )
                return True
        except Exception as e:
            print(f"Error voting: {e}")
        
        return False
    
    def add_comment(self, feedback_id, user_id, comment):
        """Add a comment to feedback"""
        try:
            result = self.feedback_collection.get(ids=[feedback_id])
            
            if result and result.get('ids'):
                feedback_data = json.loads(result['documents'][0])
                
                if 'comments' not in feedback_data:
                    feedback_data['comments'] = []
                
                feedback_data['comments'].append({
                    'user': user_id,
                    'comment': comment,
                    'date': datetime.now().isoformat()
                })
                
                self.feedback_collection.update(
                    ids=[feedback_id],
                    documents=[json.dumps(feedback_data)]
                )
                return True
        except Exception as e:
            print(f"Error adding comment: {e}")
        
        return False
    
    def update_status(self, feedback_id, new_status):
        """
        Update feedback status
        
        new_status: 'new', 'reviewing', 'planned', 'in_progress', 'completed', 'wont_fix'
        """
        try:
            result = self.feedback_collection.get(ids=[feedback_id])
            
            if result and result.get('ids'):
                feedback_data = json.loads(result['documents'][0])
                metadata = result['metadatas'][0]
                
                feedback_data['status'] = new_status
                metadata['status'] = new_status
                
                if new_status == 'completed':
                    feedback_data['completed_at'] = datetime.now().isoformat()
                
                self.feedback_collection.update(
                    ids=[feedback_id],
                    documents=[json.dumps(feedback_data)],
                    metadatas=[metadata]
                )
                return True
        except Exception as e:
            print(f"Error updating status: {e}")
        
        return False
    
    def get_stats(self):
        """Get feedback statistics"""
        all_feedback = self.get_all_feedback()
        
        stats = {
            'total': len(all_feedback),
            'by_type': {},
            'by_status': {},
            'by_priority': {},
            'top_voted': []
        }
        
        for item in all_feedback:
            # Count by type
            item_type = item.get('type', 'unknown')
            stats['by_type'][item_type] = stats['by_type'].get(item_type, 0) + 1
            
            # Count by status
            status = item.get('status', 'new')
            stats['by_status'][status] = stats['by_status'].get(status, 0) + 1
            
            # Count by priority
            priority = item.get('priority', 'medium')
            stats['by_priority'][priority] = stats['by_priority'].get(priority, 0) + 1
        
        # Top voted items
        stats['top_voted'] = sorted(all_feedback, key=lambda x: x.get('votes', 0), reverse=True)[:5]
        
        return stats


# Test
if __name__ == "__main__":
    print("Testing Feedback Manager")
    print("=" * 60)
    
    manager = FeedbackManager()
    
    # Submit sample feedback
    fb1 = manager.submit_feedback(
        user_id="william",
        feedback_type="feature",
        title="Add dark mode",
        description="Would be nice to have a dark mode toggle for night use",
        priority="medium"
    )
    
    fb2 = manager.submit_feedback(
        user_id="candyce",
        feedback_type="bug",
        title="Voice control not working",
        description="Voice button detects audio but doesn't transcribe or execute commands",
        priority="high"
    )
    
    fb3 = manager.submit_feedback(
        user_id="william",
        feedback_type="improvement",
        title="Better mobile PWA install",
        description="Make the app installable on mobile home screen without URL bar",
        priority="medium"
    )
    
    print("✓ Submitted 3 feedback items")
    
    # Vote on feedback
    manager.vote_feedback(fb1, "candyce")
    manager.vote_feedback(fb1, "william")
    manager.vote_feedback(fb2, "william")
    
    print("✓ Added votes")
    
    # Get all feedback
    all_feedback = manager.get_all_feedback()
    print(f"\n📋 All Feedback ({len(all_feedback)} items):")
    for item in all_feedback:
        print(f"\n  [{item['type'].upper()}] {item['title']}")
        print(f"  Priority: {item['priority']} | Votes: {item['votes']} | Status: {item['status']}")
        print(f"  Submitted by: {item['submitted_by']}")
    
    # Get stats
    stats = manager.get_stats()
    print("\n" + "=" * 60)
    print("📊 Statistics:")
    print(f"  Total feedback: {stats['total']}")
    print(f"  By type: {stats['by_type']}")
    print(f"  By status: {stats['by_status']}")
    
    print("\n✓ Feedback system working!")