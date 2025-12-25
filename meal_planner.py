from user_manager import UserManager
from multi_user_memory import MultiUserMemory
from datetime import datetime, timedelta
import json
import random

class MealPlanner:
    def __init__(self):
        self.user_manager = UserManager()
        self.users = self.user_manager.list_users()
        self.recipes = self._load_recipes()
        self.restaurants = self._load_restaurants()
        
    def _load_recipes(self):
        """Built-in recipe database"""
        return [
            # Quick meals (30 min or less)
            {
                "name": "Garlic Butter Salmon",
                "cuisine": "American",
                "prep_time": "25 min",
                "difficulty": "Easy",
                "tags": ["quick", "healthy", "gluten-free"],
                "ingredients": ["salmon fillets", "butter", "garlic", "lemon", "parsley", "rice"],
                "steps": "Season salmon, pan-sear in garlic butter, squeeze lemon, serve over rice."
            },
            {
                "name": "Chicken Stir Fry",
                "cuisine": "Asian",
                "prep_time": "20 min",
                "difficulty": "Easy",
                "tags": ["quick", "healthy"],
                "ingredients": ["chicken breast", "broccoli", "bell peppers", "soy sauce", "garlic", "ginger", "rice"],
                "steps": "Slice chicken, stir-fry with veggies, add sauce, serve over rice."
            },
            {
                "name": "Pasta Primavera",
                "cuisine": "Italian",
                "prep_time": "25 min",
                "difficulty": "Easy",
                "tags": ["quick", "vegetarian"],
                "ingredients": ["pasta", "zucchini", "tomatoes", "garlic", "parmesan", "olive oil", "basil"],
                "steps": "Cook pasta, sauté veggies in olive oil and garlic, toss together with parmesan."
            },
            {
                "name": "Beef Tacos",
                "cuisine": "Mexican",
                "prep_time": "25 min",
                "difficulty": "Easy",
                "tags": ["quick", "family-friendly"],
                "ingredients": ["ground beef", "taco seasoning", "tortillas", "lettuce", "tomatoes", "cheese", "sour cream"],
                "steps": "Brown beef with seasoning, warm tortillas, set up taco bar with toppings."
            },
            {
                "name": "Shrimp Scampi",
                "cuisine": "Italian",
                "prep_time": "20 min",
                "difficulty": "Easy",
                "tags": ["quick", "seafood"],
                "ingredients": ["shrimp", "linguine", "butter", "garlic", "white wine", "lemon", "parsley"],
                "steps": "Cook pasta, sauté shrimp in garlic butter and wine, toss with pasta."
            },
            # Medium prep meals
            {
                "name": "Chicken Parmesan",
                "cuisine": "Italian",
                "prep_time": "45 min",
                "difficulty": "Medium",
                "tags": ["comfort-food", "family-friendly"],
                "ingredients": ["chicken breast", "breadcrumbs", "marinara sauce", "mozzarella", "parmesan", "pasta"],
                "steps": "Bread and pan-fry chicken, top with sauce and cheese, bake until melted."
            },
            {
                "name": "Thai Curry",
                "cuisine": "Thai",
                "prep_time": "40 min",
                "difficulty": "Medium",
                "tags": ["spicy", "healthy"],
                "ingredients": ["coconut milk", "curry paste", "chicken", "bell peppers", "bamboo shoots", "basil", "rice"],
                "steps": "Simmer curry paste in coconut milk, add chicken and veggies, serve over jasmine rice."
            },
            {
                "name": "Homemade Pizza",
                "cuisine": "Italian",
                "prep_time": "50 min",
                "difficulty": "Medium",
                "tags": ["family-friendly", "fun"],
                "ingredients": ["pizza dough", "tomato sauce", "mozzarella", "pepperoni", "vegetables"],
                "steps": "Roll dough, add sauce and toppings, bake at high heat until crispy."
            },
            {
                "name": "Teriyaki Chicken Bowl",
                "cuisine": "Japanese",
                "prep_time": "35 min",
                "difficulty": "Easy",
                "tags": ["healthy", "meal-prep"],
                "ingredients": ["chicken thighs", "teriyaki sauce", "rice", "broccoli", "edamame", "sesame seeds"],
                "steps": "Grill chicken with teriyaki glaze, serve over rice with steamed veggies."
            },
            {
                "name": "Stuffed Bell Peppers",
                "cuisine": "American",
                "prep_time": "55 min",
                "difficulty": "Medium",
                "tags": ["healthy", "meal-prep"],
                "ingredients": ["bell peppers", "ground beef", "rice", "tomato sauce", "cheese", "onions"],
                "steps": "Hollow peppers, stuff with beef-rice mixture, bake with sauce and cheese."
            },
            # Weekend/longer meals
            {
                "name": "Slow Cooker Pot Roast",
                "cuisine": "American",
                "prep_time": "4-6 hours",
                "difficulty": "Easy",
                "tags": ["slow-cooker", "comfort-food"],
                "ingredients": ["beef roast", "potatoes", "carrots", "onions", "beef broth", "herbs"],
                "steps": "Place roast and veggies in slow cooker with broth and herbs, cook on low."
            },
            {
                "name": "Homemade Lasagna",
                "cuisine": "Italian",
                "prep_time": "90 min",
                "difficulty": "Medium",
                "tags": ["weekend", "comfort-food", "family-friendly"],
                "ingredients": ["lasagna noodles", "ground beef", "ricotta", "mozzarella", "marinara sauce", "parmesan"],
                "steps": "Layer noodles, meat sauce, and cheeses. Bake until bubbly and golden."
            },
            {
                "name": "BBQ Ribs",
                "cuisine": "American",
                "prep_time": "3-4 hours",
                "difficulty": "Medium",
                "tags": ["weekend", "bbq"],
                "ingredients": ["pork ribs", "bbq sauce", "dry rub spices", "coleslaw", "cornbread"],
                "steps": "Apply dry rub, slow cook or smoke ribs, glaze with BBQ sauce."
            },
            # Vegetarian options
            {
                "name": "Vegetable Curry",
                "cuisine": "Indian",
                "prep_time": "40 min",
                "difficulty": "Easy",
                "tags": ["vegetarian", "vegan", "healthy"],
                "ingredients": ["chickpeas", "coconut milk", "curry powder", "spinach", "tomatoes", "rice", "naan"],
                "steps": "Simmer chickpeas and veggies in curry coconut sauce, serve with rice and naan."
            },
            {
                "name": "Black Bean Burrito Bowls",
                "cuisine": "Mexican",
                "prep_time": "30 min",
                "difficulty": "Easy",
                "tags": ["vegetarian", "healthy", "meal-prep"],
                "ingredients": ["black beans", "rice", "corn", "avocado", "salsa", "cheese", "lime"],
                "steps": "Layer rice, seasoned beans, corn, and toppings in bowls."
            },
            {
                "name": "Mushroom Risotto",
                "cuisine": "Italian",
                "prep_time": "45 min",
                "difficulty": "Medium",
                "tags": ["vegetarian", "comfort-food"],
                "ingredients": ["arborio rice", "mushrooms", "vegetable broth", "parmesan", "white wine", "butter"],
                "steps": "Toast rice, gradually add broth while stirring, fold in sautéed mushrooms."
            },
        ]
    
    def _load_restaurants(self):
        """Restaurant/dining out options"""
        return [
            {"name": "🍕 Pizza Night Out", "type": "casual", "cuisine": "Italian"},
            {"name": "🍣 Sushi Restaurant", "type": "casual", "cuisine": "Japanese"},
            {"name": "🌮 Taco Tuesday", "type": "casual", "cuisine": "Mexican"},
            {"name": "🍔 Burger Joint", "type": "casual", "cuisine": "American"},
            {"name": "🥡 Chinese Takeout", "type": "takeout", "cuisine": "Chinese"},
            {"name": "🍝 Italian Bistro", "type": "nice", "cuisine": "Italian"},
            {"name": "🥘 Thai Restaurant", "type": "casual", "cuisine": "Thai"},
            {"name": "🍛 Indian Cuisine", "type": "casual", "cuisine": "Indian"},
            {"name": "🥗 Healthy Salad Bar", "type": "casual", "cuisine": "American"},
            {"name": "🍜 Pho/Noodle Shop", "type": "casual", "cuisine": "Vietnamese"},
        ]
        
    def get_dietary_restrictions(self):
        """Get all dietary restrictions from all users"""
        all_restrictions = set()
        
        for user_id in self.users:
            user_info = self.user_manager.get_user(user_id)
            restrictions = user_info['preferences'].get('dietary_restrictions', [])
            all_restrictions.update(restrictions)
        
        return list(all_restrictions)
    
    def get_household_interests(self):
        """Get cooking/food interests from all users"""
        all_interests = []
        
        for user_id in self.users:
            user_info = self.user_manager.get_user(user_id)
            interests = user_info['preferences'].get('interests', [])
            all_interests.extend(interests)
        
        return list(set(all_interests))
    
    def filter_recipes(self, restrictions):
        """Filter recipes based on dietary restrictions"""
        filtered = []
        
        for recipe in self.recipes:
            # Check if recipe conflicts with restrictions
            dominated_by_restriction = False
            
            for restriction in restrictions:
                restriction_lower = restriction.lower()
                
                # Check for meat restrictions
                if 'vegetarian' in restriction_lower or 'vegan' in restriction_lower:
                    meat_items = ['chicken', 'beef', 'pork', 'shrimp', 'salmon', 'fish']
                    if any(meat in ' '.join(recipe['ingredients']).lower() for meat in meat_items):
                        dominated_by_restriction = True
                        break
                
                # Check for gluten restrictions
                if 'gluten' in restriction_lower:
                    gluten_items = ['pasta', 'bread', 'tortillas', 'noodles', 'breadcrumbs']
                    if any(gluten in ' '.join(recipe['ingredients']).lower() for gluten in gluten_items):
                        if 'gluten-free' not in recipe.get('tags', []):
                            dominated_by_restriction = True
                            break
                
                # Check for dairy restrictions
                if 'dairy' in restriction_lower or 'lactose' in restriction_lower:
                    dairy_items = ['cheese', 'milk', 'butter', 'cream', 'parmesan', 'mozzarella', 'ricotta']
                    if any(dairy in ' '.join(recipe['ingredients']).lower() for dairy in dairy_items):
                        dominated_by_restriction = True
                        break
            
            if not dominated_by_restriction:
                filtered.append(recipe)
        
        return filtered if filtered else self.recipes  # Return all if nothing matches
    
    def generate_meal_plan(self, days=7, include_restaurant=True):
        """Generate an actual meal plan for the week"""
        restrictions = self.get_dietary_restrictions()
        available_recipes = self.filter_recipes(restrictions)
        
        # Shuffle to get variety
        random.shuffle(available_recipes)
        
        # Get day names starting from today
        today = datetime.now()
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        plan = []
        recipe_index = 0
        
        for i in range(days):
            day_date = today + timedelta(days=i)
            day_name = day_names[day_date.weekday()]
            
            # Add restaurant night (typically Friday or Saturday)
            if include_restaurant and day_name in ['Friday', 'Saturday'] and random.random() > 0.5:
                restaurant = random.choice(self.restaurants)
                plan.append({
                    "day": day_name,
                    "date": day_date.strftime('%b %d'),
                    "type": "restaurant",
                    "name": restaurant["name"],
                    "cuisine": restaurant["cuisine"],
                    "note": f"Dining out - {restaurant['type']}"
                })
            else:
                # Pick a recipe
                if recipe_index >= len(available_recipes):
                    random.shuffle(available_recipes)
                    recipe_index = 0
                
                recipe = available_recipes[recipe_index]
                recipe_index += 1
                
                plan.append({
                    "day": day_name,
                    "date": day_date.strftime('%b %d'),
                    "type": "home",
                    "name": recipe["name"],
                    "cuisine": recipe["cuisine"],
                    "prep_time": recipe["prep_time"],
                    "difficulty": recipe["difficulty"],
                    "ingredients": recipe["ingredients"],
                    "steps": recipe["steps"]
                })
        
        return plan
    
    def format_meal_plan(self, plan):
        """Format meal plan for display"""
        output = "🍽️ WEEKLY MEAL PLAN\n"
        output += "=" * 40 + "\n\n"
        
        for meal in plan:
            output += f"📅 {meal['day']} ({meal['date']})\n"
            
            if meal['type'] == 'restaurant':
                output += f"   {meal['name']}\n"
                output += f"   🍴 {meal['note']}\n"
            else:
                output += f"   🍳 {meal['name']} ({meal['cuisine']})\n"
                output += f"   ⏱️ {meal['prep_time']} | {meal['difficulty']}\n"
                output += f"   📝 {meal['steps']}\n"
            
            output += "\n"
        
        # Add shopping list summary
        ingredients = self.get_ingredients_from_plan(plan)
        if ingredients:
            output += "=" * 40 + "\n"
            output += "🛒 INGREDIENTS NEEDED:\n"
            for ingredient in sorted(ingredients):
                output += f"   • {ingredient}\n"
        
        return output
    
    def get_ingredients_from_plan(self, plan):
        """Extract all ingredients from a meal plan"""
        all_ingredients = set()
        
        for meal in plan:
            if meal['type'] == 'home' and 'ingredients' in meal:
                all_ingredients.update(meal['ingredients'])
        
        return list(all_ingredients)
    
    def generate_meal_plan_prompt(self, days=7):
        """Generate prompt for AI to create meal plan (legacy support)"""
        restrictions = self.get_dietary_restrictions()
        interests = self.get_household_interests()
        
        prompt = f"""Create a {days}-day meal plan for a household with these requirements:

Dietary Restrictions: {', '.join(restrictions) if restrictions else 'None'}
Household Interests: {', '.join(interests) if interests else 'General'}

Requirements:
- {days} dinner recipes (breakfast/lunch are simpler, focus on dinners)
- Mix of quick meals (30 min) and longer weekend meals
- Variety of cuisines
- Family-friendly
- Include prep time and difficulty level

For each meal, provide:
1. Meal name
2. Prep time
3. Difficulty (Easy/Medium/Hard)
4. Main ingredients (for shopping list)
5. Brief cooking steps

Format as a clear, organized plan."""
        
        return prompt
    
    def save_meal_plan(self, plan_data, week_start):
        """Save meal plan to shared memory"""
        if not self.users:
            return None
        
        # Use first user's memory to access shared collections
        memory = MultiUserMemory(self.users[0])
        
        plan_id = f"meal_plan_{week_start}"
        metadata = {
            "week_start": week_start,
            "created_at": datetime.now().isoformat(),
            "created_by": "system"
        }
        
        memory.meal_plans.add(
            documents=[json.dumps(plan_data)],
            metadatas=[metadata],
            ids=[plan_id]
        )
        
        return plan_id
    
    def get_current_meal_plan(self):
        """Get current week's meal plan"""
        if not self.users:
            return None
        
        memory = MultiUserMemory(self.users[0])
        
        # Get current week start (Monday)
        today = datetime.now()
        week_start = (today - timedelta(days=today.weekday())).strftime('%Y-%m-%d')
        plan_id = f"meal_plan_{week_start}"
        
        try:
            result = memory.meal_plans.get(ids=[plan_id])
            if result and result.get('documents'):
                return json.loads(result['documents'][0])
        except:
            pass
        
        return None
    
    def extract_shopping_items(self, meal_plan_text):
        """Extract ingredients from meal plan for shopping list"""
        ingredients = []
        
        common_items = [
            'chicken', 'beef', 'pork', 'fish', 'tofu', 'shrimp', 'salmon',
            'rice', 'pasta', 'bread', 'tortillas', 'noodles',
            'onions', 'garlic', 'tomatoes', 'potatoes', 'carrots', 'broccoli',
            'bell peppers', 'mushrooms', 'spinach', 'zucchini',
            'milk', 'eggs', 'cheese', 'butter', 'cream',
            'olive oil', 'soy sauce', 'coconut milk',
            'salt', 'pepper', 'herbs', 'spices'
        ]
        
        text_lower = meal_plan_text.lower()
        
        for item in common_items:
            if item in text_lower:
                ingredients.append(item.title())
        
        return list(set(ingredients))
    
    def add_meal_plan_to_shopping(self, meal_plan_text):
        """Add meal plan ingredients to shopping list"""
        if not self.users:
            return []
        
        ingredients = self.extract_shopping_items(meal_plan_text)
        memory = MultiUserMemory(self.users[0])
        
        added_items = []
        for ingredient in ingredients:
            item_id = memory.add_to_shopping_list(
                item=ingredient,
                category='meal_plan',
                quantity=1
            )
            added_items.append(ingredient)
        
        return added_items


# Test
if __name__ == "__main__":
    print("Testing Meal Planner")
    print("=" * 60)
    
    planner = MealPlanner()
    
    restrictions = planner.get_dietary_restrictions()
    print(f"\nHousehold dietary restrictions: {restrictions if restrictions else 'None'}")
    
    interests = planner.get_household_interests()
    print(f"Household interests: {interests if interests else 'None'}")
    
    print("\n📋 Generated Meal Plan:")
    print("-" * 60)
    plan = planner.generate_meal_plan(7)
    formatted = planner.format_meal_plan(plan)
    print(formatted)
    
    print("\n✓ Meal planner ready!")
