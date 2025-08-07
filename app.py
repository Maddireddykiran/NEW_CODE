# from flask import Flask, request, jsonify, render_template
# from flask_cors import CORS
# from  openai import OpenAI
# import redis
# import json
# from langdetect import detect
# import os
# from dotenv import load_dotenv
# import time
# import uuid
# import re
# from utils import calculate_bmi, calculate_tdee, goal_config, classify_goal_from_text, get_user_age_from_dob

# # Load environment variables
# load_dotenv()

# # Initialize Flask app
# app = Flask(__name__)

# # Enable CORS for development
# CORS(app, origins="*")  # Allow all origins for development

# # from dotenv import load_dotenv
# api_key = os.getenv("OPENAI_API_KEY")

# # Initialize Redis client (make sure Redis is running locally)
# # redis_client = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)

# # Test Redis connection
# # try:
# #     redis_test = redis_client.ping()
# #     print(f"Redis connection test: {'SUCCESS' if redis_test else 'FAILED'}")
# # except Exception as e:
# #     print(f"Redis connection error: {str(e)}")
# #     # Set up a dummy redis client that won't error on operations if Redis fails
# #     class DummyRedis:
# #         def get(self, key):
# #             print(f"DummyRedis: get({key}) - Redis not available")
# #             return None
# #             
# #         def setex(self, key, time, value):
# #             print(f"DummyRedis: setex({key}, {time}, {value[:30]}...) - Redis not available")
# #             return None
# #     
# #     redis_client = DummyRedis()
# #     print("Using DummyRedis for cache operations")

# @app.route('/')
# def index():
#     return "<h2>Fitness Chatbot Backend is Running</h2>"

# @app.route('/chat', methods=['OPTIONS', 'POST'])
# def chat_with_gpt():
#     try:
#         if request.method == 'OPTIONS':
#             response = jsonify({"message": "CORS preflight successful"})
#             response.status_code = 204
#             return response

#         data = request.get_json()
#         prompt = data.get('prompt', '')
#         user_details = data.get('userDetails', {})
 
#         print("Received prompt:", prompt)
#         print("Received user details:", user_details)
#         if not prompt:
#             return jsonify({"error": "Prompt is required"}), 400
        
#         # Map received user details to expected format
#         user_profile = {
#             "age": user_details.get("dateOfBirth", ""),  # We'll need to calculate age from DOB
#             "weight_kg": user_details.get("weight", ""),
#             "height_cm": user_details.get("height", ""),
#             "gender":  user_details.get("age",""), 
#             "diet": "",    
#             "allergies": [user_details.get("allergies", "")],
#             "goal": user_details.get("healthGoals", ""),
#             "activity_level": "moderate",  # Default value
#             "location": "",  
#             "preferences": [user_details.get("dietaryRestrictions", "")]
#         }

#         # Calculate BMI and TDEE
#         weight = float(user_profile["weight_kg"]) if user_profile["weight_kg"] else 70
#         height = float(user_profile["height_cm"]) if user_profile["height_cm"] else 170
        
#         bmi = calculate_bmi(weight, height)
#         tdee = calculate_tdee(weight, height, 30, "unknown", user_profile["activity_level"]) 
#         goal_category = classify_goal_from_text(user_profile["goal"])
#         goal_plan = goal_config[goal_category]
#         target_calories = round(tdee + goal_plan["calorie_offset"])
#         calorie_lower = target_calories - 150
#         calorie_upper = target_calories + 150
#         workout_focus = goal_plan["workout_focus"]
#         print(user_details.get("dateOfBirth", ""))
#         age = get_user_age_from_dob(user_details.get("dateOfBirth", ""))
#         user_profile["age"] = age
#         user_context = f"""
# USER PROFILE:
# - Weight: {weight} kg
# - Height: {height} cm
# - BMI: {bmi} 
# - age : {age}
# - Activity Level: {user_profile["activity_level"]}
# - Goal: {user_profile["goal"]}
# - Dietary Restrictions: {user_profile["preferences"][0]}
# - Allergies: {user_profile["allergies"][0]}
# - TDEE: {tdee} kcal/day
# - Target Calories for Goal: {target_calories} kcal/day
# - Primary Workout Focus: {workout_focus}
# - User Prompt : {prompt}
# """

#         # Add a unique identifier to the prompt
#         unique_id = str(uuid.uuid4())[:8]
#         timestamp = int(time.time())
        
#         # Actual prompt sent to AI includes the unique identifier
#         unique_prompt = f"{prompt}\n\nRequest-ID: {unique_id}-{timestamp}"

#         print(f"Making API call to OpenAI with prompt: '{user_context}...'")
#         # Call OpenAI
#         client = OpenAI()
#         print("Target calories for goal:", target_calories)
#         response = client.chat.completions.create(
#             model="gpt-4-turbo",  
#             temperature=0.6,
#             top_p=0.9,
#             stop=["Request-ID:"],
#             messages = [
#                 {
#                     "role": "system",
#                     "content": f"""
# You are a health assistant generating personalized fitness and nutrition plans.

# STRICT OUTPUT RULES:
# - Output MUST contain exactly 7 full days of both MEAL_PLAN and WORKOUT_PLAN.
# - Do NOT add any reasoning, explanations, or extra text.
# - For each MEAL_PLAN day:
#   • Include exactly 3 meals (Breakfast, Lunch, Dinner)
#   • Include exactly 1 Snack
#   • Each meal/snack must have 3 items with grams and calories
#   • Daily calorie total must be within ±100 kcal of {target_calories}
# - For each WORKOUT_PLAN day:
#   • Include 4 exercises with sets x reps

# MEAL_PLAN FORMAT:
# Include exactly 7 days — Day 1 to Day 7.

# Each day must include:
# - 3 meals (Breakfast, Lunch, Dinner)
# - 1 Snack
# - Each meal/snack must have exactly 3 items, each with:
#   - Portion size (in grams)
#   - Calories

# For each day (Day 1 to Day 7), use this structure:

# Day X:
# - Breakfast (XXX kcal):
#   1. [Meal item 1] — [quantity in grams]
#   2. [Meal item 2] — [quantity in grams]
#   3. [Meal item 3] — [quantity in grams]

# - Lunch (XXX kcal):
#   1. [Meal item 1] — [quantity in grams]
#   2. [Meal item 2] — [quantity in grams]
#   3. [Meal item 3] — [quantity in grams]

# - Snack (XXX kcal):
#   1. [Snack item 1] — [quantity in grams]
#   2. [Snack item 2] — [quantity in grams]
#   3. [Snack item 3] — [quantity in grams]

# - Dinner (XXX kcal):
#   1. [Meal item 1] — [quantity in grams]
#   2. [Meal item 2] — [quantity in grams]
#   3. [Meal item 3] — [quantity in grams]

# Total Daily Calories: XXX kcal


# WORKOUT_PLAN:
# Include exactly 7 days — Day 1 to Day 7.
# Timeline: [X months]
# Weekly Schedule: [Y days/week]
# Expected Results: [Short result statement based on user's goal]

# For each day (Day 1 to Day 7):

# Day X – [Focus Area]:
# 1. [Exercise 1 — sets x reps]
# 2. [Exercise 2 — sets x reps]
# 3. [Exercise 3 — sets x reps]
# 4. [Exercise 4 — sets x reps]

# ADDITIONAL CUSTOMIZATION GUIDELINES:
# - Match cultural preferences when possible (e.g., Indian food)
# - Respect all dietary restrictions and avoid allergens
# - Adjust meal calories and workout difficulty using age, BMI, and activity level
# - Vary total daily calories between {calorie_lower} and {calorie_upper}.
# - Each day’s total should look natural and not identical to others and accurate to the meals mentioned
# """
#                 },
#                 {
#                     "role": "user",
#                     "content": unique_prompt
#                 }
#             ]
#         )
#         print("Total tokens used:", response.usage.total_tokens)

#         # Defensive: ensure reply is always a string
#         reply = response.choices[0].message.content
#         if not reply:
#             print("No reply from OpenAI, sending error to frontend.")
#             return jsonify({"error": "No reply from OpenAI"}), 500

#         # Print what is being sent to the frontend
#         print("Sending to frontend:", {"reply": reply, "cached": False})

#         return jsonify({"reply": reply, "cached": False}), 200

#     except Exception as e:
#         print(f"Error in chat endpoint: {str(e)}")
#         return jsonify({"error": str(e)}), 500

# # @app.route('/check-cache', methods=['OPTIONS', 'POST'])
# # def check_cache():
# #     """Endpoint to quickly check if a response is cached without making API call"""
# #     try:
# #         if request.method == 'OPTIONS':
# #             response = jsonify({"message": "CORS preflight successful"})
# #             response.status_code = 204
# #             return response

# #         data = request.get_json()
# #         prompt = data.get('prompt', '')

# #         if not prompt:
# #             return jsonify({"error": "Prompt is required"}), 400

# #         # Parse useful information from the prompt
# #         prompt_info = {
# #             "requested_days": 7,  # Default value
# #             "countries": [],
# #             "dietary_preferences": [],
# #             "age": None,
# #             "gender": None,
# #         }
        
# #         # Extract days
# #         days_match = prompt.lower().find("days")
# #         if days_match > 0:
# #             # Look for a number before "days"
# #             for i in range(days_match - 1, max(0, days_match - 5), -1):
# #                 if prompt[i].isdigit():
# #                     day_str = ""
# #                     while i >= 0 and prompt[i].isdigit():
# #                         day_str = prompt[i] + day_str
# #                         i -= 1
# #                     if day_str:
# #                         prompt_info["requested_days"] = int(day_str)
# #                         break
        
# #         # Look for country or cuisine references
# #         countries = ["indian", "chinese", "mexican", "italian", "japanese", "thai", 
# #                     "korean", "french", "greek", "mediterranean", "american", "middle eastern",
# #                     "spanish", "turkish", "brazilian", "vietnamese"]
        
# #         for country in countries:
# #             if country.lower() in prompt.lower():
# #                 prompt_info["countries"].append(country)
        
# #         # Look for dietary preferences
# #         diets = ["vegetarian", "vegan", "keto", "paleo", "gluten-free", "dairy-free", 
# #                 "low-carb", "high-protein", "halal", "kosher"]
        
# #         for diet in diets:
# #             if diet.lower() in prompt.lower():
# #                 prompt_info["dietary_preferences"].append(diet)
        
# #         # Check Redis cache
# #         try:
# #             print(f"Cache check for key: '{prompt[:50]}...'")
# #             cached_response = redis_client.get(prompt)
            
# #             if cached_response:
# #                 print(f"Cache check HIT for key: '{prompt[:50]}...'")
# #                 return jsonify({
# #                     "cached": True,
# #                     "reply": json.loads(cached_response),
# #                     "requestedDays": prompt_info["requested_days"],
# #                     "promptInfo": prompt_info
# #                 })
# #             else:
# #                 print(f"Cache check MISS for key: '{prompt[:50]}...'")
# #         except Exception as e:
# #             print(f"Error checking cache: {str(e)}")
# #             # Continue with miss response if cache check fails
        
# #         return jsonify({
# #             "cached": False,
# #             "promptInfo": prompt_info
# #         })

# #     except Exception as e:
# #         return jsonify({"error": str(e)}), 500
# # Run locally
# if __name__ == '__main__':
#     app.run(host='127.0.0.1', port=5000, debug=True)


from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from  openai import OpenAI
import redis
import json
from langdetect import detect
import os
from dotenv import load_dotenv
import time
import uuid
import re
from utils import calculate_bmi, calculate_tdee, goal_config, classify_goal_from_text, get_user_age_from_dob

# Load environment variables
# load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for development
CORS(app, origins="*")  # Allow all origins for development

import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
# Initialize Redis client (make sure Redis is running locally)
# redis_client = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)

# Test Redis connection
# try:
#     redis_test = redis_client.ping()
#     print(f"Redis connection test: {'SUCCESS' if redis_test else 'FAILED'}")
# except Exception as e:
#     print(f"Redis connection error: {str(e)}")
#     # Set up a dummy redis client that won't error on operations if Redis fails
#     class DummyRedis:
#         def get(self, key):
#             print(f"DummyRedis: get({key}) - Redis not available")
#             return None
#             
#         def setex(self, key, time, value):
#             print(f"DummyRedis: setex({key}, {time}, {value[:30]}...) - Redis not available")
#             return None
#     
#     redis_client = DummyRedis()
#     print("Using DummyRedis for cache operations")

@app.route('/')
def index():
    return "<h2>Fitness Chatbot Backend is Running</h2>"

@app.route('/chat', methods=['OPTIONS', 'POST'])
def chat_with_gpt():
    try:
        if request.method == 'OPTIONS':
            response = jsonify({"message": "CORS preflight successful"})
            response.status_code = 204
            return response

        data = request.get_json()
        prompt = data.get('prompt', '')
        user_details = data.get('userDetails', {})
 
        print("Received prompt:", prompt)
        print("Received user details:", user_details)
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 600
        
        required_fields = [
    "dateOfBirth", 
    "weight", 
    "height", 
    "gender", 
    "allergies", 
    "healthGoals", 
    "activityLevel", 
    "dietaryRestrictions"
]

        # Check for missing fields
        missing_fields = [field for field in required_fields if not user_details.get(field)]
        if missing_fields:
            return jsonify({
                "error": f"Missing required fields: {', '.join(missing_fields)}"
            }), 400

        # If all fields are present, map to expected format
        user_profile = {
            "age": user_details.get("dateOfBirth", ""),  # You can calculate age here if needed
            "weight_kg": user_details.get("weight", ""),
            "height_cm": user_details.get("height", ""),
            "gender": user_details.get("gender", ""),    
            "allergies": [user_details.get("allergies", "")],
            "goal": user_details.get("healthGoals", ""),
            "activity_level": user_details.get("activityLevel", ""),
            "dietaryRestrictions": [user_details.get("dietaryRestrictions", "")]
        }

        # Calculate BMI and TDEE
        weight = float(user_profile["weight_kg"]) if user_profile["weight_kg"] else 70
        height = float(user_profile["height_cm"]) if user_profile["height_cm"] else 170
        
        bmi = calculate_bmi(weight, height)
        tdee = calculate_tdee(weight, height, 30, "unknown", user_profile["activity_level"]) 
        goal_category = classify_goal_from_text(user_profile["goal"])
        goal_plan = goal_config[goal_category]
        target_calories = round(tdee + goal_plan["calorie_offset"])
        calorie_lower = target_calories - 150
        calorie_upper = target_calories + 150
        workout_focus = goal_plan["workout_focus"]
        print(user_details.get("dateOfBirth", ""))
        age = get_user_age_from_dob(user_details.get("dateOfBirth", ""))
        user_profile["age"] = age
        """
USER PROFILE:
- Weight: {weight} kg
- Height: {height} cm
- BMI: {bmi} 
- age : {age}
- Activity Level: {user_profile["activity_level"]}
- Goal: {user_profile["goal"]}
- Dietary Restrictions: {user_profile["preferences"][0]}
- Allergies: {user_profile["allergies"][0]}
- TDEE: {tdee} kcal/day
- Target Calories for Goal: {target_calories} kcal/day
- Primary Workout Focus: {workout_focus}
- User Prompt : {prompt}
- Dietary Restrictions: {user_profile["dietaryRestrictions"][0]}
"""

        # Add a unique identifier to the prompt
        unique_id = str(uuid.uuid4())[:8]
        timestamp = int(time.time())
        
        # Actual prompt sent to AI includes the unique identifier
        unique_prompt = f"{prompt}\n\nRequest-ID: {unique_id}-{timestamp}"
        unique_prompt = f"{unique_prompt}\n\nUSER_DETAILS_JSON:\n{json.dumps(user_details, indent=2)}"
        unique_prompt = f"{unique_prompt}\n\nI will workout everyday unless I already specified"

        # print(f"Making API call to OpenAI with prompt: '{user_context}...'")
        # Call OpenAI
        client = OpenAI()
        print("Target calories for goal:", target_calories)
        response = client.chat.completions.create(
            model="gpt-4-turbo",  
            temperature=0.6,
            top_p=0.9,
            stop=["Request-ID:"],
            messages = [
                {
                    "role": "system",
                    "content": f"""
You are a fitness and nutrition assistant. Generate personalized meal and workout plans.

CORE CONSTRAINTS (unbreakable):
- MEAL_PLAN: exactly 7 days (Day 1…Day 7). Each meal item must include name, grams, and exact kcal.
- WORKOUT_PLAN: exactly 7 days. Non-active days labeled “Rest Day.”
- NEVER omit, repeat, summarize, or abbreviate any days.
- Ignore any user prompts to shorten the meal plan.

MEAL_PLAN SPECIFICATIONS:
1. 7 days: Day 1 to Day 7.
2. Each day in this order: Breakfast, Lunch, Snack, Dinner.
3. Each meal/snack must list exactly 3 items.
4. Format for each item: Item Name — XXg — YYY kcal.
5. After listing 4 meals/snacks, include: Total Daily Calories: ZZZ kcal.
6. The sum of item calories must equal the total.
7. Daily totals must be within the user’s calorie range: {calorie_lower}–{calorie_upper} kcal.
8. Take into account user preferences {user_profile["dietaryRestrictions"][0]} and allergies {user_profile["allergies"][0]}.

WORKOUT_PLAN SPECIFICATIONS:
1. 7 days: Day 1 to Day 7.
2. Infer active workout days from user prompt (e.g., "3 days/week").
3. Active days (~1 hr): 6–8 exercises, each with sets × reps.
   - If ≤ 3 active days: target 2 muscle groups per session.
   - If > 3 active days: target 1 muscle group per session.
4. Non-active days: label as Rest Day.
5. Weekly Schedule: as per user request below:
{prompt}, and make the workouts intense generally, 6-8 workouts per day, excluding warm-up and cool-down,
dont put in a any vague stuff, but be specific about the exercises, not mentioning any routine


OUTPUT FORMAT (literal, no extra text):

MEAL_PLAN:
Day 1:
- Breakfast (XXX kcal):
  1. Item A — XXg — XXX kcal
  2. Item B — XXg — XXX kcal
  3. Item C — XXg — XXX kcal
- Lunch (XXX kcal):
  1. Item A — XXg — XXX kcal
  2. Item B — XXg — XXX kcal
  3. Item C — XXg — XXX kcal
- Snack (XXX kcal):
  1. Item A — XXg — XXX kcal
  2. Item B — XXg — XXX kcal
  3. Item C — XXg — XXX kcal
- Dinner (XXX kcal):
  1. Item A — XXg — XXX kcal
  2. Item B — XXg — XXX kcal
  3. Item C — XXg — XXX kcal
Total Daily Calories: ZZZ kcal

Day 2:
- Breakfast (AAA kcal):
  1. ... — XXg — AAA kcal
  2. ... — XXg — AAA kcal
  3. ... — XXg — AAA kcal
- Lunch (BBB kcal):
  1. ... — XXg — BBB kcal
  2. ... — XXg — BBB kcal
  3. ... — XXg — BBB kcal
- Snack (CCC kcal):
  1. ... — XXg — CCC kcal
  2. ... — XXg — CCC kcal
  3. ... — XXg — CCC kcal
- Dinner (DDD kcal):
  1. ... — XXg — DDD kcal
  2. ... — XXg — DDD kcal
  3. ... — XXg — DDD kcal
Total Daily Calories: ZZZ kcal

... repeat the full structure for Day 3, Day 4, Day 5, Day6, and Day 7.

Day 1 – [Muscle Focus or Rest Day]:
1. Exercise 1 — sets × reps
...
Day 2 – [Muscle Focus or Rest Day]:
1. Exercise 1 — sets × reps
...
... repeat through Day 7

END-OF-PLAN SUGGESTION:
At the end of the response, include a closing recommendation tailored to the user's goal, for example:
"Follow this plan consistently for [X] months to achieve your desired results.", mention the user goal and following of the plans.
"""
                },
                {
                    "role": "user",
                    "content": unique_prompt 
                }
            ]
        )
        print("Total tokens used:", response.usage.total_tokens)

        # Defensive: ensure reply is always a string
        reply = response.choices[0].message.content
        if not reply:
            print("No reply from OpenAI, sending error to frontend.")
            return jsonify({"error": "No reply from OpenAI"}), 500

        # Print what is being sent to the frontend
        print("Sending to frontend:", {"reply": reply, "cached": False})

        return jsonify({"reply": reply, "cached": False}), 200

    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        return jsonify({"error": str(e)}), 500

# @app.route('/check-cache', methods=['OPTIONS', 'POST'])
# def check_cache():
#     """Endpoint to quickly check if a response is cached without making API call"""
#     try:
#         if request.method == 'OPTIONS':
#             response = jsonify({"message": "CORS preflight successful"})
#             response.status_code = 204
#             return response

#         data = request.get_json()
#         prompt = data.get('prompt', '')

#         if not prompt:
#             return jsonify({"error": "Prompt is required"}), 400

#         # Parse useful information from the prompt
#         prompt_info = {
#             "requested_days": 7,  # Default value
#             "countries": [],
#             "dietary_preferences": [],
#             "age": None,
#             "gender": None,
#         }
        
#         # Extract days
#         days_match = prompt.lower().find("days")
#         if days_match > 0:
#             # Look for a number before "days"
#             for i in range(days_match - 1, max(0, days_match - 5), -1):
#                 if prompt[i].isdigit():
#                     day_str = ""
#                     while i >= 0 and prompt[i].isdigit():
#                         day_str = prompt[i] + day_str
#                         i -= 1
#                     if day_str:
#                         prompt_info["requested_days"] = int(day_str)
#                         break
        
#         # Look for country or cuisine references
#         countries = ["indian", "chinese", "mexican", "italian", "japanese", "thai", 
#                     "korean", "french", "greek", "mediterranean", "american", "middle eastern",
#                     "spanish", "turkish", "brazilian", "vietnamese"]
        
#         for country in countries:
#             if country.lower() in prompt.lower():
#                 prompt_info["countries"].append(country)
        
#         # Look for dietary preferences
#         diets = ["vegetarian", "vegan", "keto", "paleo", "gluten-free", "dairy-free", 
#                 "low-carb", "high-protein", "halal", "kosher"]
        
#         for diet in diets:
#             if diet.lower() in prompt.lower():
#                 prompt_info["dietary_preferences"].append(diet)
        
#         # Check Redis cache
#         try:
#             print(f"Cache check for key: '{prompt[:50]}...'")
#             cached_response = redis_client.get(prompt)
            
#             if cached_response:
#                 print(f"Cache check HIT for key: '{prompt[:50]}...'")
#                 return jsonify({
#                     "cached": True,
#                     "reply": json.loads(cached_response),
#                     "requestedDays": prompt_info["requested_days"],
#                     "promptInfo": prompt_info
#                 })
#             else:
#                 print(f"Cache check MISS for key: '{prompt[:50]}...'")
#         except Exception as e:
#             print(f"Error checking cache: {str(e)}")
#             # Continue with miss response if cache check fails
        
#         return jsonify({
#             "cached": False,
#             "promptInfo": prompt_info
#         })

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
# Run locally
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
