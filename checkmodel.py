import google.generativeai as genai

# ⚠️ 必须把你的 AIza 开头的 Key 填在这里
API_KEY = "AIzaSyDM3eNaFQValFCrRWiv9FYulLzs6lF6dOI"

genai.configure(api_key=API_KEY)

print("正在查询你的 API Key 支持的模型列表...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"查询失败: {e}")