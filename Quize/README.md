```markdown
# 🧠 AI Quiz Generator using Streamlit

This app generates topic-based quizzes using OpenAI GPT models and tracks your weaker areas using a pie chart.

## 🚀 Features
- Multi-topic input
- Difficulty levels (Easy / Medium / Hard)
- Timer with auto-submit
- Tab-switch warning (3 warnings → auto-submit)
- Hard topic analysis (Pie chart)
- `.env` based secure API key loading

## ⚙️ Setup
1. Clone repo & install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file:
   ```bash
   OPENAI_API_KEY=sk-your_api_key_here
   ```
3. Run the app:
   ```bash
   streamlit run streamlit_app.py
   ```
```
