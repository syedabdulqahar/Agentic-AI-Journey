import asyncio          # Library for running async (non-blocking) code
import json             # Library to convert JSON text <-> Python dictionaries
import logging          # Library for writing log messages to a file
import sys              # Library for system actions, here used to exit the program
from dataclasses import dataclass, field  # Shortcut for writing simple data-holding classes
import os               # Library to read environment variables (e.g. from .env)
import httpx            # Library for making HTTP requests (talking to the LLM server)
from dotenv import load_dotenv  # Function that loads a .env file into environment variables

load_dotenv()           # Reads the .env file so os.getenv() can see its values
 
# ---- Settings read from the .env file ----
API_KEY = os.getenv("LLM_API_KEY")        # Your secret key that proves you're allowed to use the API
BASE_URL = os.getenv("LLM_BASE_URL")      # Address of the LLM server, e.g. https://api.example.com/v1
MODEL = os.getenv("LLM_MODEL")            # Name of the model to use, e.g. "gpt-4o-mini"
PRICE_IN = float(os.getenv("PRICE_PER_1K_INPUT", "0"))   # Cost per 1000 input tokens; defaults to 0 if missing
PRICE_OUT = float(os.getenv("PRICE_PER_1K_OUTPUT", "0")) # Cost per 1000 output tokens; defaults to 0 if missing
MAX_HISTORY = 20          # Maximum number of messages to keep in memory (older ones get dropped)

# ---- Logging setup ----
logging.basicConfig(
    filename="chat.log",          # Write logs to this file instead of the terminal
    level=logging.INFO,           # Record INFO messages and above (INFO, WARNING, ERROR)
    format="%(asctime)s %(levelname)s %(message)s ",  # Each log line starts with time and level
)
log = logging.getLogger("chatbot")  # messages

# ---- Data containers ----
@dataclass                    # Automatically generates __init__ and other helper methods for this class
class Message:
    """Ek chat message ka data. Har message ka do hissa hota hai."""  # Docstring: one chat message has two parts
    role: str                 # Who sent it: "user", "assistant", or "system"
    content: str              # The actual text of the message

@dataclass
class ChatState:
    # List of all messages so far. field(default_factory=list) gives each new ChatState its OWN empty list.
    history: list[Message] = field(default_factory=list)
    total_cost: float = 0.0   # Running total of money spent, starts at zero

# ---- Function that talks to the LLM and streams the reply ----
async def stream_reply(client: httpx.AsyncClient, state: ChatState) -> tuple[str, dict | None]: # return(response:str,usage:dict |   )
    # Build the request body that will be sent to the server as JSON 
    body = {
        "model": MODEL,          # Which model should answer
        # Convert every Message object into a plain dict the API understands
        "messages": [{"role": m.role, "content": m.content} for m in state.history],
        "stream": True,          # Ask the server to send the reply piece by piece
        "stream_options": {"include_usage": True},  # Ask the server to include token counts at the end
    }

    # HTTP header that carries the API key for authentication
    headers = {"Authorization": f"Bearer {API_KEY}"}

    parts: list[str] = []    # Empty list where each small piece of the reply will be stored
    usage = None             # Will hold token-count info later; None for now

    # Open a streaming POST request. The connection stays open while we read chunks.
    async with client.stream(
        "POST", f"{BASE_URL}/chat/completions", headers=headers, json=body
    ) as resp:               # resp is the response object from the server
        # If the server returned an error (anything other than 200 OK)...
        if resp.status_code != 200:
            error_body = (await resp.aread()).decode()   # Read the error text and convert bytes to a string
            raise RuntimeError(f"API error {resp.status_code}: {error_body}")  # Stop and report the error

        # Read the response one line at a time as it arrives
        async for line in resp.aiter_lines():
            # Streaming data lines start with "data: ". Skip anything else (like blank lines).
            if not line.startswith("data: "):
                continue     # Jump to the next line
            # Remove the "data: " prefix to get the actual JSON text
            payload = line[len("data: "):]
            # The server sends this special marker when the reply is finished
            if payload == "[DONE]":
                break        # Leave the loop; there's nothing more to read
            chunk = json.loads(payload)   # Convert the JSON text into a Python dictionary
            # The final chunk may contain token usage info. Save it if present.
            if chunk.get("usage"):
                usage = chunk["usage"]
            # "choices" is a list of possible answers; we use the first one. Default to [] if missing.
            choices = chunk.get("choices") or []
            if choices:      # Only continue if the list is not empty
                # Get the new text piece from delta.content. Use {} and None as safe fallbacks.
                token = choices[0].get("delta", {}).get("content")
                if token:    # Skip empty or None values
                    print(token, end="", flush=True)  # Show the piece now; no newline; flush pushes it out immediately
                    parts.append(token)               # Save the piece so we can build the full reply later

    print()                  # Move to a new line after the reply is complete
    # Join all small pieces into one string, and return it along with the usage info
    return "".join(parts), usage

# ---- Main chat loop ----
async def main() -> None:
    """
    Program ka mukhya function. Ye loop tab tak chalta hai jab tak user 'quit' na likhe.
    """  # Docstring: the main function; this loop runs until the user types 'quit'

    # Print a welcome banner
    print("------------------------------------------------------- ")
    print("----------------- CLI CHATBOT ------------------------- ")
    print("------------------------------------------------------- ")

    # If no API key was found in .env, show a message and exit with error code 1
    if not API_KEY:
        print("LLM_API_KEY NOT FOUND.")
        sys.exit(1)

    state = ChatState()      # Create a fresh chat state (empty history, zero cost)
    print("Quit karne ke liye 'quit' likhen.\n")  # Tell user how to exit ("\n" adds a blank line)

    # Create one HTTP client for the whole session; it closes automatically at the end
    async with httpx.AsyncClient(timeout=60) as client:
        while True:          # Repeat forever until we hit break
            # Show a prompt and wait for the user to type something. .strip() removes extra spaces.
            user_text = input("-> YOU : ").strip()

            # If the user typed quit or exit (any capitalization), leave the loop
            if user_text.lower() in {"quit", "exit"}:
                break

            # If the input is empty, ignore it and ask again
            if not user_text:
                continue     # Skip the rest of this loop iteration

            # Save the user's message in history so the LLM sees it
            state.history.append(Message("user", user_text))
            print("-> BOT : ", end="")   # Print the bot label without a newline; the reply will follow it

            try:
                # Call the streaming function; it prints the reply and returns the full text and usage
                reply, usage = await stream_reply(client, state)
            except httpx.TimeoutException:
                # The request took longer than 60 seconds
                print("\n[timeout: dobara try karen]")   # Tell the user to try again
                state.history.pop()  # Remove the failed user message so it isn't sent again next time
                continue             # Go back to asking for input
            except Exception as e:   # Catch any other error (network problem, bad API response, etc.)
                log.error("call failed: %s", e)   # Record the error in chat.log
                print(f"\n[error: {e}]")          # Show the error to the user
                state.history.pop()               # Remove the failed user message
                continue

            # Save the bot's full reply so future questions have context
            state.history.append(Message("assistant", reply))
            # Keep only the last MAX_HISTORY messages. Older ones are dropped to limit request size and cost.
            state.history = state.history[-MAX_HISTORY:]

            # If the server sent token usage info, calculate the cost
            if usage:
                t_in = usage.get("prompt_tokens", 0)       # Number of input tokens (what we sent)
                t_out = usage.get("completion_tokens", 0)  # Number of output tokens (what the model wrote)
                # Cost = (tokens / 1000) * price per 1000 tokens, for input and output separately
                cost = t_in / 1000 * PRICE_IN + t_out / 1000 * PRICE_OUT
                state.total_cost += cost                   # Add this turn's cost to the running total
                # Write the numbers to the log file. %d is an integer, %.6f is a decimal with 6 places.
                log.info("tokens in=%d out=%d cost=$%.6f total=$%.6f",
                         t_in, t_out, cost, state.total_cost)
            else:
                # The server didn't send usage info, so we can't calculate cost for this turn
                log.warning("usage data nahi aaya, tokens log nahi hue")

    # Loop ended (user typed quit). Show the total estimated cost. :.6f means 6 decimal places.
    print(f"\nBye! Total estimated cost: ${state.total_cost:.6f}")

# This block runs main() only when the file is executed directly (not when imported)
if __name__ == "__main__":
    asyncio.run(main())  # Starts the async event loop and runs main()