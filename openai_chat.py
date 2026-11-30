from openai import OpenAI
from dotenv import load_dotenv
from model import dic_for_model
from rich.console import Console
from rich.padding import Padding
from rich.panel import Panel
import os

load_dotenv()
# hent API-nøkkelen
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


client = OpenAI(api_key=OPENAI_API_KEY)

openai_models = dic_for_model()

response_id = None

def decision():
    while True:
        try: 
            user_promt = input("You: ")
            if user_promt.strip().lower() == "q":
                print("Goodbye!")
                break
            decision = client.decisions.create(
                model="gpt-6-luna",
                input= user_promt,
                questions = [
                    {
                        "type": "choice",
                        "name": "model_choice",
                        "instructions": "Which AI models should be used for this task?",
                        "choices": [
                            {"value": "Fast", "description": "Quick responses."},
                            {"value": "Thorough", "description": "Detailed analysis."}
                        ],
                    },
                ],
            )
            answer = decision.answers[0]
            
            if answer.type == "refusal":
                print(f"Refusal: {answer.type}")

            elif answer.type == "choice":
                model_to_use = openai_models.get(answer.choice)
                if model_to_use is None:
                    print(f"Error: Model '{answer.choice}' not found in the dictionary.",  end="\n\n")
                    continue

                print(f"Model that is used: {model_to_use} (confidence: {answer.confidence})", end="\n\n")
                chat_with_gpt(model_to_use, user_promt)

        except Exception as e:
            print(f"Error: {e} ")
    
    
    


def chat_with_gpt(model_to_use, user_promt):
    global response_id
    promt = user_promt
    model = model_to_use
        
    try:
        response = client.responses.create(
            model= model,
            input= promt,
            stream= True,
            previous_response_id= response_id,
        )
        for event in response:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
            elif event.type == "response.completed":
                response_id = event.response.id
            elif event.type == "response.incomplete":
                response_id = event.response.id
            elif event.type == "error":
                print(f"Error: {event.error.message}")
        print("\n")

    except Exception as e:
        print(f"Error: {e} ")





if __name__ == "__main__":
    console = Console()
    console.print(Padding(Panel("Welcome to the Decision Lab! Type 'q' to quit."), (1, 2)))
    decision()