import os
import json
import random
import time
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Read API key
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("❌ OPENAI_API_KEY not found in .env file! Please add it before running.")

# Create client
client = OpenAI(api_key=api_key)

def generate_quiz_questions(topics, difficulty="medium", num_questions=5):
    """
    Generate random quiz questions using OpenAI.
    Ensures valid JSON and proper retry handling.
    """
    questions = []
    max_retries = 3
    model_list = ["gpt-4o-mini", "gpt-3.5-turbo"]  # fallback order

    for model in model_list:
        retries = max_retries
        while len(questions) < num_questions and retries > 0:
            try:
                remaining = num_questions - len(questions)
                random_seed = random.randint(1000, 9999)
                prompt = (
                    f"Generate {remaining} {difficulty}-level multiple-choice questions "
                    f"on the topics: {', '.join(topics)}. "
                    f"Each question must have: 'topic', 'question', 'options' (4 unique), and 'answer'. "
                    f"Return valid JSON array only — no explanations or extra text. (seed={random_seed})"
                )

                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You are a quiz generator that returns JSON only."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.8,
                )

                content = response.choices[0].message.content.strip()

                # Try to parse JSON safely
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()

                new_questions = json.loads(content)

                # Ensure list format
                if isinstance(new_questions, dict):
                    new_questions = [new_questions]

                if not isinstance(new_questions, list):
                    raise ValueError("Invalid JSON structure")

                # Add unique questions
                for q in new_questions:
                    if q not in questions and len(questions) < num_questions:
                        questions.append(q)

            except Exception as e:
                print(f"[ERROR with {model}] {e}")
                retries -= 1
                time.sleep(2)

        # Break early if enough questions generated
        if len(questions) >= num_questions:
            break

    if not questions:
        print("❌ Failed to generate questions. Check your API key, model access, or internet.")
        return []

    # Trim if extra
    if len(questions) > num_questions:
        questions = questions[:num_questions]

    print(f"✅ Generated {len(questions)} questions successfully.")
    return questions
