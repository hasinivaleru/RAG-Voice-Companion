import os
import requests

from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()


OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY"
)

OPENROUTER_URL = (
    "https://openrouter.ai/api/v1/chat/completions"
)


def generate_answer(question, retrieved_chunks):

    # Combine retrieved chunks into one context

    context = "\n\n".join(
        chunk["chunk"]
        for chunk in retrieved_chunks
    )


    # Create RAG prompt

    prompt = f"""
You are a helpful assistant answering questions
using the provided context.

Use ONLY the information contained in the context.

If the answer cannot be found in the context,
say that you do not have enough information.

Context:
----------------
{context}
----------------

Question:
{question}

Answer:
"""


    # Send request to OpenRouter

    response = requests.post(

        OPENROUTER_URL,

        headers={
            "Authorization":
                f"Bearer {OPENROUTER_API_KEY}",

            "Content-Type":
                "application/json"
        },

        json={

            "model": "openrouter/free",

            "messages": [

                {
                    "role": "user",
                    "content": prompt
                }

            ]

        },

        timeout=60
    )


    # Raise error if API request failed

    response.raise_for_status()


    # Convert response to JSON

    data = response.json()


    # Extract generated answer

    answer = data["choices"][0]["message"]["content"]


    return answer
