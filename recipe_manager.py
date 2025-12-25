from multi_user_memory import MultiUserMemory
from user_manager import UserManager
from datetime import datetime
import json
import re

class RecipeManager:
    def __init__(self):
        self.user_manager = UserManager()
        self.users = self.user_manager.list_users()
        
        # Use shared memory for recipes (household can share recipes)
        if self.users:
            self.memory = MultiUserMemory(self.users[0])
        else:
            raise Exception("No users found")
    
    def add_recipe(self, name, ingredients, instructions, 
                   cook_time=None, prep_time=None, servings=None, 
                   tags=None, category=None, difficulty="medium",
                   added_by="system"):
        """Add a new recipe to the database"""
        
        recipe_id = f"recipe_{int(datetime.now().timestamp() * 1000)}"
        
        # Create recipe document
        recipe_data = {
            "name": name,
            "ingredients": ingredients if isinstance(ingredients, list) else [ingredients],
            "instructions": instructions,
            "cook_time": cook_time or "Not specified",
            "prep_time": prep_time or "Not specified",
            "servings": servings or "Not specified",
            "tags": tags or [],
            "category": category or "other",
            "difficulty": difficulty,
            "added_by": added_by,
            "created_at": datetime.now().isoformat(),
            "times_made": 0,
            "rating": 0,
            "notes": []
        }
        
        metadata = {
            "name": name,
            "category": category or "other",
            "difficulty": difficulty,
            "tags": json.dumps(tags or []),
            "added_by": added_by,
            "created_at": datetime.now().isoformat()
        }
        
        # Store in shared recipe collection
        try:
            # Get or create recipe collection
            recipe_collection = self.memory.shared_client.get_or_create_collection("recipes")
            
            recipe_collection.add(
                documents=[json.dumps(recipe_data)],
                metadatas=[metadata],
                ids=[recipe_id]
            )
            
            return recipe_id
        except Exception as e:
            print(f"Error adding recipe: {e}")
            return None
    
    def get_all_recipes(self):
        """Get all recipes"""
        try:
            recipe_collection = self.memory.shared_client.get_or_create_collection("recipes")
            results = recipe_collection.get()
            
            recipes = []
            if results and results.get('ids'):
                for i, recipe_id in enumerate(results['ids']):
                    recipe_data = json.loads(results['documents'][i])
                    recipe_data['id'] = recipe_id
                    recipe_data['metadata'] = results['metadatas'][i]
                    recipes.append(recipe_data)
            
            return recipes
        except Exception as e:
            print(f"Error getting recipes: {e}")
            return []
    
    def get_recipe(self, recipe_id):
        """Get a single recipe by ID"""
        try:
            recipe_collection = self.memory.shared_client.get_or_create_collection("recipes")
            result = recipe_collection.get(ids=[recipe_id])
            
            if result and result.get('ids'):
                recipe_data = json.loads(result['documents'][0])
                recipe_data['id'] = recipe_id
                recipe_data['metadata'] = result['metadatas'][0]
                return recipe_data
        except Exception as e:
            print(f"Error getting recipe: {e}")
        
        return None
    
    def search_recipes(self, query, category=None, tags=None):
        """Search recipes by name, ingredients, or tags"""
        all_recipes = self.get_all_recipes()
        results = []
        
        query_lower = query.lower() if query else ""
        
        for recipe in all_recipes:
            # Check category filter
            if category and recipe.get('category') != category:
                continue
            
            # Check tags filter
            if tags:
                recipe_tags = recipe.get('tags', [])
                if not any(tag in recipe_tags for tag in tags):
                    continue
            
            # Search in name, ingredients, tags
            if query:
                searchable = (
                    recipe['name'].lower() + " " +
                    " ".join(recipe.get('ingredients', [])).lower() + " " +
                    " ".join(recipe.get('tags', [])).lower()
                )
                
                if query_lower in searchable:
                    results.append(recipe)
            else:
                results.append(recipe)
        
        return results
    
    def get_recipes_by_category(self, category):
        """Get all recipes in a category"""
        return self.search_recipes(query=None, category=category)
    
    def get_recipes_by_tag(self, tag):
        """Get all recipes with a specific tag"""
        return self.search_recipes(query=None, tags=[tag])
    
    def add_ingredients_to_shopping(self, recipe_id):
        """Add recipe ingredients to shopping list"""
        recipe = self.get_recipe(recipe_id)
        
        if not recipe:
            return False
        
        added_items = []
        for ingredient in recipe.get('ingredients', []):
            # Parse ingredient (simple version - could be enhanced)
            # Extract just the item name (remove quantities)
            item = re.sub(r'^\d+\s*(cup|tbsp|tsp|oz|lb|g|kg|ml|l)s?\s+', '', ingredient, flags=re.IGNORECASE)
            item = item.strip()
            
            if item:
                self.memory.add_to_shopping_list(
                    item=item,
                    category='recipe',
                    quantity=1
                )
                added_items.append(item)
        
        return added_items
    
    def increment_times_made(self, recipe_id):
        """Track how many times a recipe has been made"""
        try:
            recipe = self.get_recipe(recipe_id)
            if recipe:
                recipe['times_made'] = recipe.get('times_made', 0) + 1
                
                recipe_collection = self.memory.shared_client.get_or_create_collection("recipes")
                recipe_collection.update(
                    ids=[recipe_id],
                    documents=[json.dumps(recipe)]
                )
                return True
        except Exception as e:
            print(f"Error updating recipe: {e}")
        
        return False
    
    def add_recipe_note(self, recipe_id, note):
        """Add a note/review to a recipe"""
        try:
            recipe = self.get_recipe(recipe_id)
            if recipe:
                if 'notes' not in recipe:
                    recipe['notes'] = []
                
                recipe['notes'].append({
                    'note': note,
                    'date': datetime.now().isoformat()
                })
                
                recipe_collection = self.memory.shared_client.get_or_create_collection("recipes")
                recipe_collection.update(
                    ids=[recipe_id],
                    documents=[json.dumps(recipe)]
                )
                return True
        except Exception as e:
            print(f"Error adding note: {e}")
        
        return False
    
    def get_categories(self):
        """Get all recipe categories"""
        recipes = self.get_all_recipes()
        categories = set()
        
        for recipe in recipes:
            cat = recipe.get('category', 'other')
            categories.add(cat)
        
        return sorted(list(categories))
    
    def get_all_tags(self):
        """Get all unique tags"""
        recipes = self.get_all_recipes()
        tags = set()
        
        for recipe in recipes:
            recipe_tags = recipe.get('tags', [])
            tags.update(recipe_tags)
        
        return sorted(list(tags))


# Test and add sample recipes
if __name__ == "__main__":
    print("Testing Recipe Manager")
    print("=" * 60)
    
    manager = RecipeManager()
    
    # Add sample recipes
    print("\nAdding sample recipes...")
    
    recipe1 = manager.add_recipe(
        name="Quick Stir-Fry",
        ingredients=[
            "2 cups mixed vegetables",
            "1 lb chicken breast or tofu",
            "3 tbsp soy sauce",
            "2 cups cooked rice",
            "2 cloves garlic",
            "1 tbsp vegetable oil"
        ],
        instructions="""1. Heat oil in a large pan or wok over high heat
2. Add minced garlic and cook for 30 seconds
3. Add protein and cook until browned
4. Add vegetables and stir-fry for 5 minutes
5. Add soy sauce and toss to coat
6. Serve over rice""",
        cook_time="15 minutes",
        prep_time="10 minutes",
        servings="4",
        tags=["quick", "easy", "weeknight"],
        category="dinner",
        difficulty="easy"
    )
    
    recipe2 = manager.add_recipe(
        name="Classic Pasta Marinara",
        ingredients=[
            "1 lb pasta",
            "2 cups marinara sauce",
            "1/4 cup parmesan cheese",
            "Fresh basil",
            "2 cloves garlic",
            "2 tbsp olive oil"
        ],
        instructions="""1. Cook pasta according to package directions
2. Heat olive oil in a pan
3. Add minced garlic and cook 1 minute
4. Add marinara sauce and simmer 10 minutes
5. Toss with cooked pasta
6. Top with parmesan and fresh basil""",
        cook_time="20 minutes",
        prep_time="5 minutes",
        servings="4",
        tags=["vegetarian", "italian", "easy"],
        category="dinner",
        difficulty="easy"
    )
    
    recipe3 = manager.add_recipe(
        name="Chocolate Chip Cookies",
        ingredients=[
            "2 1/4 cups flour",
            "1 cup butter softened",
            "3/4 cup sugar",
            "3/4 cup brown sugar",
            "2 eggs",
            "2 tsp vanilla extract",
            "1 tsp baking soda",
            "1 tsp salt",
            "2 cups chocolate chips"
        ],
        instructions="""1. Preheat oven to 375°F
2. Mix butter and sugars until creamy
3. Beat in eggs and vanilla
4. In separate bowl, combine flour, baking soda, and salt
5. Gradually blend dry ingredients into butter mixture
6. Stir in chocolate chips
7. Drop rounded tablespoons onto ungreased cookie sheets
8. Bake 9-11 minutes until golden brown
9. Cool on baking sheet 2 minutes, then transfer to wire rack""",
        cook_time="11 minutes",
        prep_time="15 minutes",
        servings="48 cookies",
        tags=["dessert", "baking", "classic"],
        category="dessert",
        difficulty="easy"
    )
    
    print(f"✓ Added 3 sample recipes")
    
    # Test search
    print("\n" + "=" * 60)
    print("Testing search...")
    
    results = manager.search_recipes("pasta")
    print(f"\nSearch 'pasta': {len(results)} results")
    for r in results:
        print(f"  • {r['name']}")
    
    # Test category filter
    print("\n" + "=" * 60)
    dinner_recipes = manager.get_recipes_by_category("dinner")
    print(f"\nDinner recipes: {len(dinner_recipes)}")
    for r in dinner_recipes:
        print(f"  • {r['name']} ({r['cook_time']})")
    
    # Test tags
    print("\n" + "=" * 60)
    easy_recipes = manager.get_recipes_by_tag("easy")
    print(f"\nEasy recipes: {len(easy_recipes)}")
    for r in easy_recipes:
        print(f"  • {r['name']}")
    
    print("\n✓ Recipe manager ready!")