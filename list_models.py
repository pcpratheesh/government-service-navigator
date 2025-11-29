import google.generativeai as genai
import os

# Configure API key (you'll need to set your GOOGLE_API_KEY environment variable)
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("Please set GOOGLE_API_KEY environment variable")
    exit(1)

genai.configure(api_key=api_key)

print("Available Gemini Models:")
print("=" * 50)

for model in genai.list_models():
    print(f"Model: {model.name}")
    print(f"Display Name: {model.display_name}")
    print(f"Description: {model.description}")
    print(f"Supported Generation Methods: {model.supported_generation_methods}")
    print(f"Input Token Limit: {model.input_token_limit}")
    print(f"Output Token Limit: {model.output_token_limit}")
    print("-" * 50)