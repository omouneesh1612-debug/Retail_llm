import google.generativeai as genai

# Pass your key directly
genai.configure(api_key="AIzaSyDxPKTbN4WpVrvjfxRvnCupSYIaY_ZTlQg")

print("Checking available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f" - {m.name}")
except Exception as e:
    print(f"Error: {e}")