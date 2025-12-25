import chromadb
from chromadb.config import Settings
from datetime import datetime
from pathlib import Path
import json

class MultiUserMemory:
    def __init__(self, user_id, base_dir="./user_data"):
        self.user_id = user_id
        self.user_dir = Path(base_dir) / user_id
        self.user_dir.mkdir(parents=True, exist_ok=True)
        
        # Personal collections (private to this user)
        personal_db = str(self.user_dir / "memory")
        self.personal_client = chromadb.PersistentClient(path=personal_db)
        
        self.personal_tasks = self.personal_client.get_or_create_collection(f"{user_id}_tasks")
        self.personal_notes = self.personal_client.get_or_create_collection(f"{user_id}_notes")
        self.personal_goals = self.personal_client.get_or_create_collection(f"{user_id}_goals")
        
        # Shared collections (accessible to all users)
        shared_dir = Path(base_dir) / "shared" / "memory"
        shared_dir.mkdir(parents=True, exist_ok=True)
        self.shared_client = chromadb.PersistentClient(path=str(shared_dir))
        
        self.shared_tasks = self.shared_client.get_or_create_collection("shared_tasks")
        self.shopping_list = self.shared_client.get_or_create_collection("shopping_list")
        self.meal_plans = self.shared_client.get_or_create_collection("meal_plans")
    
    # ========== PERSONAL TASKS ==========
    
    def add_personal_task(self, description, priority="medium", due_date=None, tags=None):
        """Add a task private to this user"""
        task_id = f"{self.user_id}_task_{int(datetime.now().timestamp() * 1000)}"
        metadata = {
            "user_id": self.user_id,
            "priority": priority,
            "due_date": due_date or "none",
            "status": "pending",
            "tags": json.dumps(tags or []),
            "created_at": datetime.now().isoformat()
        }
        
        self.personal_tasks.add(
            documents=[description],
            metadatas=[metadata],
            ids=[task_id]
        )
        return task_id
    
    def get_personal_tasks(self, status="pending"):
        """Get user's personal tasks"""
        try:
            results = self.personal_tasks.get()
            tasks = []
            
            if results and results.get('ids'):
                for i, task_id in enumerate(results['ids']):
                    if results['metadatas'][i]['status'] == status:
                        tasks.append({
                            'id': task_id,
                            'description': results['documents'][i],
                            'metadata': results['metadatas'][i]
                        })
            return tasks
        except Exception as e:
            print(f"Error getting personal tasks: {e}")
            return []
    
    def complete_personal_task(self, task_id):
        """Mark a personal task as complete"""
        try:
            task = self.personal_tasks.get(ids=[task_id])
            if task and task.get('ids'):
                metadata = task['metadatas'][0]
                metadata['status'] = 'completed'
                metadata['completed_at'] = datetime.now().isoformat()
                
                self.personal_tasks.update(
                    ids=[task_id],
                    metadatas=[metadata]
                )
                return True
        except Exception as e:
            print(f"Error completing task: {e}")
        return False
    
    # ========== SHARED TASKS ==========
    
    def add_shared_task(self, description, assigned_to=None, priority="medium", due_date=None):
        """Add a task shared with household"""
        task_id = f"shared_task_{int(datetime.now().timestamp() * 1000)}"
        metadata = {
            "created_by": self.user_id,
            "assigned_to": assigned_to or "anyone",
            "priority": priority,
            "due_date": due_date or "none",
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        self.shared_tasks.add(
            documents=[description],
            metadatas=[metadata],
            ids=[task_id]
        )
        return task_id
    
    def get_shared_tasks(self, assigned_to=None, status="pending"):
        """Get shared household tasks"""
        try:
            results = self.shared_tasks.get()
            tasks = []
            
            if results and results.get('ids'):
                for i, task_id in enumerate(results['ids']):
                    metadata = results['metadatas'][i]
                    if metadata['status'] == status:
                        # Filter by assignment if specified
                        if assigned_to is None or metadata['assigned_to'] in [assigned_to, "anyone"]:
                            tasks.append({
                                'id': task_id,
                                'description': results['documents'][i],
                                'metadata': metadata
                            })
            return tasks
        except Exception as e:
            print(f"Error getting shared tasks: {e}")
            return []
    
    def complete_shared_task(self, task_id):
        """Mark a shared task as complete"""
        try:
            task = self.shared_tasks.get(ids=[task_id])
            if task and task.get('ids'):
                metadata = task['metadatas'][0]
                metadata['status'] = 'completed'
                metadata['completed_at'] = datetime.now().isoformat()
                metadata['completed_by'] = self.user_id
                
                self.shared_tasks.update(
                    ids=[task_id],
                    metadatas=[metadata]
                )
                return True
        except Exception as e:
            print(f"Error completing shared task: {e}")
        return False
    
    # ========== SHOPPING LIST ==========
    
    def add_to_shopping_list(self, item, category="general", quantity=1):
        """Add item to shared shopping list"""
        # Check if item already exists
        existing = self.get_shopping_list(status="needed")
        for existing_item in existing:
            if existing_item['item'].lower() == item.lower():
                # Update quantity instead of adding duplicate
                old_qty = existing_item['metadata'].get('quantity', 1)
                new_metadata = existing_item['metadata'].copy()
                new_metadata['quantity'] = old_qty + quantity
                
                self.shopping_list.update(
                    ids=[existing_item['id']],
                    metadatas=[new_metadata]
                )
                return existing_item['id']
        
        # Add new item
        item_id = f"shop_{int(datetime.now().timestamp() * 1000)}"
        metadata = {
            "category": category,
            "quantity": quantity,
            "added_by": self.user_id,
            "status": "needed",
            "created_at": datetime.now().isoformat()
        }
        
        self.shopping_list.add(
            documents=[item],
            metadatas=[metadata],
            ids=[item_id]
        )
        return item_id
    
    def get_shopping_list(self, status="needed"):
        """Get shopping list items"""
        try:
            results = self.shopping_list.get()
            items = []
            
            if results and results.get('ids'):
                for i, item_id in enumerate(results['ids']):
                    if results['metadatas'][i]['status'] == status:
                        items.append({
                            'id': item_id,
                            'item': results['documents'][i],
                            'metadata': results['metadatas'][i]
                        })
            return items
        except Exception as e:
            print(f"Error getting shopping list: {e}")
            return []
    
    def mark_shopping_item_bought(self, item_id):
        """Mark shopping item as purchased"""
        try:
            item = self.shopping_list.get(ids=[item_id])
            if item and item.get('ids'):
                metadata = item['metadatas'][0]
                metadata['status'] = 'bought'
                metadata['bought_at'] = datetime.now().isoformat()
                metadata['bought_by'] = self.user_id
                
                self.shopping_list.update(
                    ids=[item_id],
                    metadatas=[metadata]
                )
                return True
        except Exception as e:
            print(f"Error marking item as bought: {e}")
        return False
    
    # ========== NOTES ==========
    
    def add_note(self, content, tags=None):
        """Add a personal note"""
        note_id = f"{self.user_id}_note_{int(datetime.now().timestamp() * 1000)}"
        metadata = {
            "tags": json.dumps(tags or []),
            "created_at": datetime.now().isoformat()
        }
        
        self.personal_notes.add(
            documents=[content],
            metadatas=[metadata],
            ids=[note_id]
        )
        return note_id
    
    def search_notes(self, query, n_results=5):
        """Search personal notes"""
        try:
            results = self.personal_notes.query(
                query_texts=[query],
                n_results=n_results
            )
            return results
        except Exception as e:
            print(f"Error searching notes: {e}")
            return None


# Test the memory system
if __name__ == "__main__":
    print("Testing Multi-User Memory System")
    print("=" * 50)
    
    # Test with William
    william_memory = MultiUserMemory("william")
    
    # Add personal task
    task_id = william_memory.add_personal_task(
        "Review project proposal",
        priority="high",
        due_date="2024-01-15"
    )
    print(f"✓ Added personal task: {task_id}")
    
    # Add shared task
    shared_id = william_memory.add_shared_task(
        "Clean the garage",
        assigned_to="anyone",
        priority="medium"
    )
    print(f"✓ Added shared task: {shared_id}")
    
    # Add to shopping list
    shop_id = william_memory.add_to_shopping_list("Milk", category="dairy", quantity=1)
    print(f"✓ Added to shopping list: {shop_id}")
    
    # Get tasks
    personal_tasks = william_memory.get_personal_tasks()
    shared_tasks = william_memory.get_shared_tasks()
    shopping = william_memory.get_shopping_list()
    
    print(f"\nWilliam's personal tasks: {len(personal_tasks)}")
    print(f"Shared household tasks: {len(shared_tasks)}")
    print(f"Shopping list items: {len(shopping)}")
    
    # Test with Candyce - she should see the same shared data
    candyce_memory = MultiUserMemory("candyce")
    candyce_shared = candyce_memory.get_shared_tasks()
    candyce_shopping = candyce_memory.get_shopping_list()
    
    print(f"\nCandyce sees {len(candyce_shared)} shared tasks")
    print(f"Candyce sees {len(candyce_shopping)} shopping items")
    
    print("\n✓ Memory system working!")