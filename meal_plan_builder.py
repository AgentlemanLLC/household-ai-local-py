from recipe_manager import RecipeManager
from meal_planner import MealPlanner
from datetime import datetime, timedelta
import random

class MealPlanBuilder:
    def __init__(self):
        self.recipe_manager = RecipeManager()
        self.meal_planner = MealPlanner()
    
    def build_weekly_plan(self, num_days=7, include_restaurants=1):
        """Build a meal plan using saved recipes"""
        
        # Get all recipes
        all_recipes = self.recipe_manager.get_all_recipes()
        
        if len(all_recipes) < 3:
            return {
                'error': 'Not enough recipes in database. Add at least 3 recipes first!',
                'suggestion': 'Click "+ Add Recipe" to save your favorite recipes.'
            }
        
        # Categorize recipes
        quick_meals = [r for r in all_recipes if 'quick' in r.get('tags', []) or r.get('difficulty') == 'easy']
        weekend_meals = [r for r in all_recipes if r.get('difficulty') in ['medium', 'hard']]
        
        # If not enough categorized, use all
        if not quick_meals:
            quick_meals = all_recipes
        if not weekend_meals:
            weekend_meals = all_recipes
        
        # Build meal plan
        plan = []
        used_recipes = set()
        
        for day in range(num_days):
            day_num = day + 1
            day_name = (datetime.now() + timedelta(days=day)).strftime('%A')
            
            # Weekend gets fancier meals
            is_weekend = day_name in ['Saturday', 'Sunday']
            
            # Restaurant nights
            if include_restaurants > 0 and day_num % 3 == 0 and include_restaurants > len([p for p in plan if p.get('type') == 'restaurant']):
                plan.append({
                    'day': day_num,
                    'day_name': day_name,
                    'type': 'restaurant',
                    'name': 'Restaurant Night',
                    'suggestion': 'Try a new local restaurant or order your favorite takeout',
                    'note': 'No cooking needed!'
                })
                continue
            
            # Pick a recipe
            pool = weekend_meals if is_weekend else quick_meals
            available = [r for r in pool if r['id'] not in used_recipes]
            
            if not available:
                # Reset if we've used everything
                used_recipes.clear()
                available = pool
            
            recipe = random.choice(available)
            used_recipes.add(recipe['id'])
            
            plan.append({
                'day': day_num,
                'day_name': day_name,
                'type': 'recipe',
                'recipe_id': recipe['id'],
                'name': recipe['name'],
                'prep_time': recipe.get('prep_time', 'N/A'),
                'cook_time': recipe.get('cook_time', 'N/A'),
                'difficulty': recipe.get('difficulty', 'medium'),
                'servings': recipe.get('servings', 'N/A'),
                'ingredients': recipe.get('ingredients', [])
            })
        
        # Generate shopping list from selected recipes
        shopping_list = self._generate_shopping_list([p for p in plan if p.get('type') == 'recipe'])
        
        return {
            'plan': plan,
            'shopping_list': shopping_list,
            'total_recipes': len([p for p in plan if p.get('type') == 'recipe']),
            'restaurant_nights': len([p for p in plan if p.get('type') == 'restaurant'])
        }
    
    def _generate_shopping_list(self, recipe_plans):
        """Generate consolidated shopping list from recipe plans"""
        all_ingredients = []
        
        for plan in recipe_plans:
            all_ingredients.extend(plan.get('ingredients', []))
        
        # Simple consolidation (could be enhanced with quantity parsing)
        unique_ingredients = {}
        for ingredient in all_ingredients:
            # Simple deduplication by lowercase name
            key = ingredient.lower()
            if key not in unique_ingredients:
                unique_ingredients[key] = ingredient
        
        return sorted(list(unique_ingredients.values()))
    
    def format_plan_for_display(self, plan_data):
        """Format meal plan for nice display"""
        if 'error' in plan_data:
            return f"❌ {plan_data['error']}\n\n💡 {plan_data['suggestion']}"
        
        output = "🍽️ YOUR WEEKLY MEAL PLAN\n"
        output += "=" * 60 + "\n\n"
        
        for meal in plan_data['plan']:
            output += f"Day {meal['day']} - {meal['day_name']}\n"
            output += f"{'─' * 40}\n"
            
            if meal['type'] == 'restaurant':
                output += f"🏪 {meal['name']}\n"
                output += f"   {meal['suggestion']}\n"
                output += f"   💡 {meal['note']}\n\n"
            else:
                output += f"👨‍🍳 {meal['name']}\n"
                output += f"   ⏱️  Prep: {meal['prep_time']} | Cook: {meal['cook_time']}\n"
                output += f"   📊 Difficulty: {meal['difficulty']}\n"
                output += f"   🍽️  Servings: {meal['servings']}\n\n"
        
        output += "\n" + "=" * 60 + "\n"
        output += "🛒 SHOPPING LIST\n"
        output += "=" * 60 + "\n\n"
        
        for ingredient in plan_data['shopping_list']:
            output += f"  □ {ingredient}\n"
        
        output += f"\n📊 Summary: {plan_data['total_recipes']} home-cooked meals, "
        output += f"{plan_data['restaurant_nights']} restaurant nights\n"
        
        return output


# Test
if __name__ == "__main__":
    print("Testing Meal Plan Builder")
    print("=" * 60)
    
    builder = MealPlanBuilder()
    plan = builder.build_weekly_plan(7, include_restaurants=2)
    
    formatted = builder.format_plan_for_display(plan)
    print(formatted)