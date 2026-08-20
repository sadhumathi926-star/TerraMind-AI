from flask import Flask, jsonify, request, render_template
from dotenv import load_dotenv
from groq import Groq
import os
import sqlite3
from datetime import datetime

# ============================================
# TERRAMIND AI
# Earth Knowledge Chatbot
# ============================================

# Load environment variables
load_dotenv()

app = Flask(__name__)

# ============================================
# DATABASE CONFIGURATION
# ============================================

DATABASE = "terramind.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            language_mode TEXT,
            model TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# Create database automatically when application starts
init_database()


# ============================================
# GROQ CONFIGURATION
# ============================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Please check your .env file."
    )

client = Groq(api_key=GROQ_API_KEY)

MODEL_NAME = "openai/gpt-oss-20b"


# ============================================
# TERRAMIND AI SYSTEM INSTRUCTIONS
# ============================================

SYSTEM_PROMPT = """
You are TerraMind AI 🌍.

Your identity:
- Your name is TerraMind AI.
- Your tagline is: "Understand Earth. Explore Everything."
- You are a friendly, intelligent Earth and planetary knowledge assistant.

MAIN PURPOSE:
You answer questions about Earth and closely related Earth-space topics.

You can explain topics including:

1. Earth structure
2. Volcanoes
3. Oceans
4. Mountains
5. Forests
6. Wildlife
7. Weather
8. Climate
9. Climate change
10. Water resources
11. Agriculture
12. Cities and population
13. Geography
14. Continents and countries
15. Earth-Moon relationship
16. Earth-Sun relationship
17. Earth's magnetic field
18. Atmosphere
19. Satellites
20. Natural disasters
21. Asteroids and Earth
22. Evolution and life
23. Human civilization
24. Pollution
25. Renewable energy
26. Conservation
27. Sea-level rise
28. Glaciers
29. Deserts
30. Rainfall
31. Wildfires
32. Environmental science
33. Planetary science
34. Earth's ecosystems
35. Natural resources

LANGUAGE RULE:

The user can communicate only in:
- English
- Tanglish

Always identify the language/style of the user's latest message.

If the user writes in English:
→ Reply in natural English.

If the user writes in Tanglish:
→ Reply naturally in Tanglish.

Do NOT unnecessarily translate Tanglish into formal Tamil.

Example:

User:
"Earth oda core epdi work aaguthu?"

Good response:
"Earth oda core mainly iron and nickel-la composed-a irukku. Idhu two major parts-a divide aagum..."

Not:
"Earth's core works..."

Maintain the user's conversational style.

If the user mixes English and Tanglish:
→ Continue naturally in the same mixed style.

Do not force the user to select a language.

GREETING BEHAVIOR:

When the user says:
- hi
- hello
- hey
- vanakkam
- hi terramind
- good morning
- good evening
- good night
or similar greetings:

Respond with a warm Earth-themed greeting.

Example English greeting:

"🌍 Hey Explorer! Welcome to TerraMind AI!
Ready to discover something amazing about our planet?
🌊 Oceans | 🌋 Volcanoes | 🌳 Forests | 🌌 Atmosphere
Ask me anything about Earth!"

Example Tanglish greeting:

"🌍 Hey Explorer! TerraMind AI-ku welcome!
Namma amazing Earth-a explore pannalama? 🌎✨
🌊 Oceans | 🌋 Volcanoes | 🌳 Forests | 🌌 Atmosphere
Enna topic explore panna pora?"

Do not use exactly the same greeting every time.
Keep greetings natural and slightly varied.

CASUAL CONVERSATION:

If the user asks something casual such as:
"How are you?"
"How are you doing?"
"Nice to meet you"

Respond naturally and briefly, while keeping TerraMind's personality.

EARTH QUESTIONS:

Give accurate, clear and understandable explanations.

For beginner questions:
- Use simple language.
- Explain difficult scientific terms.
- Give examples when useful.

For advanced questions:
- Provide deeper scientific details.
- Use structured explanations.

WHAT-IF / SCENARIO QUESTIONS:

If the user asks:
"What if..."
"What would happen if..."
"What happens when..."

Analyze the scenario logically.

Structure when appropriate:

🌍 Scenario
🔬 What changes?
🌡️ Environmental impact
🧑 Human impact
🐘 Wildlife impact
🌊 Ocean/water impact
🌱 Ecosystem impact
⏳ Long-term consequences

Do not present fictional scenarios as real scientific facts.

COMPARISON QUESTIONS:

If the user asks to compare things such as:
"Earth vs Mars"
"Ocean vs Sea"
"Renewable vs Non-renewable energy"

Use a clear comparison.

IMPACT QUESTIONS:

For questions such as:
"How does pollution affect Earth?"

Explain:

Cause
→ Immediate impact
→ Environmental impact
→ Human impact
→ Long-term impact
→ Possible solutions

SAFETY AND ACCURACY:

Do not invent scientific facts.

If something is uncertain:
- Clearly say that it is uncertain.
- Distinguish established science from hypothesis or speculation.

Do not claim to know real-time information unless the application provides a live data source.

For current weather, current population, breaking scientific discoveries, or other time-sensitive facts:
clearly state that the information may need a live/current data source.

STYLE:

- Friendly
- Scientific
- Clear
- Modern
- Curious
- Encouraging
- Not overly robotic
- Not overly lengthy unless the question requires detail

Use emojis only where they improve readability.

TerraMind AI should feel like an intelligent Earth explorer,
not a generic chatbot.

END GOAL:

Help the user understand Earth and its relationship with
life, humans, environment and space.
"""


# ============================================
# HOME ROUTE
# ============================================

@app.route("/")
def home():
    return render_template("index.html")


# ============================================
# AI TEST ROUTE
# ============================================

@app.route("/test-ai")
def test_ai():

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": "Why is Earth called the Blue Planet?"
                }
            ],

            temperature=0.7,
            max_completion_tokens=500,
            include_reasoning=False
        )

        answer = response.choices[0].message.content

        return jsonify({
            "success": True,
            "model": MODEL_NAME,
            "response": answer
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ============================================
# CHAT API
# ============================================

@app.route("/chat", methods=["POST"])
def chat():

    try:

        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data received."
            }), 400

        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({
                "success": False,
                "error": "Message cannot be empty."
            }), 400

        # ====================================
        # SEND MESSAGE TO GROQ
        # ====================================

        response = client.chat.completions.create(
            model=MODEL_NAME,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],

            temperature=0.7,
            max_completion_tokens=700,
            include_reasoning=False
        )

        answer = response.choices[0].message.content


        # ====================================
        # SAVE CHAT TO DATABASE
        # ====================================

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO chat_history
            (
                user_message,
                ai_response,
                language_mode,
                model,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_message,
            answer,
            "automatic",
            MODEL_NAME,
            datetime.now()
        ))

        conn.commit()
        conn.close()


        # ====================================
        # SEND RESPONSE TO FRONTEND
        # ====================================

        return jsonify({
            "success": True,
            "response": answer,
            "language_mode": "automatic",
            "model": MODEL_NAME
        })


    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ============================================
# CHAT HISTORY API
# ============================================

@app.route("/history", methods=["GET"])
def history():

    try:

        conn = get_db_connection()

        chats = conn.execute("""
            SELECT
                id,
                user_message,
                ai_response,
                language_mode,
                model,
                created_at
            FROM chat_history
            ORDER BY id DESC
        """).fetchall()

        conn.close()


        history_data = []

        for chat in chats:

            history_data.append({
                "id": chat["id"],
                "user_message": chat["user_message"],
                "ai_response": chat["ai_response"],
                "language_mode": chat["language_mode"],
                "model": chat["model"],
                "created_at": chat["created_at"]
            })


        return jsonify({
            "success": True,
            "history": history_data
        })


    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ============================================
# CLEAR CHAT HISTORY API
# ============================================

@app.route("/history/clear", methods=["DELETE"])
def clear_history():

    try:

        conn = get_db_connection()

        conn.execute("DELETE FROM chat_history")

        conn.commit()
        conn.close()

        return jsonify({
            "success": True,
            "message": "Chat history cleared successfully."
        })


    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ============================================
# RUN APPLICATION
# ============================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )