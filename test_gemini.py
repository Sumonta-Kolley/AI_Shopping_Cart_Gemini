# test_gemini.py
# Quick test of the Gemini connection.

from ai_assistant import ask_gemini

response = ask_gemini("Give me five practical tips to save money while shopping.")
print(response)