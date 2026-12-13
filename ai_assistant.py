# ai_assistant.py
# Google Gemini integration.
# Gemini only ADVISES. It never changes the cart.

import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from cart_operations import calculate_subtotal, export_cart_text

# Load GEMINI_API_KEY and GEMINI_MODEL from the .env file
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

client = None
if API_KEY:
    client = genai.Client(api_key=API_KEY)


# ----------------------------------
# COMMON GEMINI FUNCTION
# ----------------------------------
def ask_gemini(prompt):
    if client is None:
        return "Gemini API key is missing. Check your .env file."

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=2000,
            ),
        )
        return response.text or "No response generated."
    except Exception as error:
        return "Gemini error: " + str(error)
    


# ----------------------------------
# 1. SHOPPING CART ANALYSIS
# ----------------------------------
def analyze_cart(cart):
    cart_report = export_cart_text(cart)
    prompt = f"""
You are an intelligent shopping assistant.
Analyze this shopping cart:

{cart_report}

Explain:
1. Overall shopping summary.
2. Expensive purchases.
3. Budget-saving opportunities.
4. Suggestions for better shopping.

Use simple language.
"""
    return ask_gemini(prompt)


# ----------------------------------
# 2. BUDGET BASED RECOMMENDATION
# ----------------------------------
def budget_recommendation(cart, budget):
    cart_report = export_cart_text(cart)
    prompt = f"""
You are a budget shopping advisor.

Current shopping cart:
{cart_report}

Customer budget: Rs. {budget}
Current cart subtotal: Rs. {calculate_subtotal(cart)}

Suggest:
1. Whether the cart is within budget.
2. Which expenses could be reduced.
3. Practical shopping suggestions.
4. Ways to save money.

Do not invent actual product prices.
"""
    return ask_gemini(prompt)


# ----------------------------------
# 3. PRODUCT COMPARISON
# ----------------------------------
def compare_products(cart):
    cart_report = export_cart_text(cart)
    prompt = f"""
Compare the products in this shopping cart:

{cart_report}

Explain:
1. Which products are expensive.
2. Which products are economical.
3. Relative price differences.
4. General buying considerations.

Use only the supplied product information.
"""
    return ask_gemini(prompt)


# ----------------------------------
# 4. SHOPPING ADVICE (Q&A)
# ----------------------------------
def shopping_advice(cart, question):
    cart_report = export_cart_text(cart)
    prompt = f"""
You are a helpful shopping assistant.

Shopping cart:
{cart_report}

User question:
{question}

Answer clearly and practically.
Do not assume products that are not in the cart.
"""
    return ask_gemini(prompt)


# ----------------------------------
# 5. SHOPPING LIST SUGGESTIONS
# ----------------------------------
def suggest_shopping_list(budget, purpose):
    prompt = f"""
Create a practical shopping list.

Available budget: Rs. {budget}
Shopping purpose: {purpose}

Suggest suitable categories of products.
Give approximate price ranges clearly labelled as estimates.
Keep the total estimated cost within budget.
"""
    return ask_gemini(prompt)