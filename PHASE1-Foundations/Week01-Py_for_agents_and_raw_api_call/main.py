import asyncio  # asynchronous code ko likhna 
import json # python obj -> json and json -> python obj
import logging # python ki library that make the diary of program tokens and cost of LLMAPI save in a fle
import os # performing operating system operation through python
import sys # 

from dataclasses import dataclass, field

import httpx
from dotenv import load_dotenv

# ---------- 1. Config ----------
load_dotenv()  # .env file se values load karta hai

API_KEY = os.getenv("LLM_API_KEY")  # key code mein nahi, .env mein
BASE_URL = os.getenv("LLM_BASE_URL")
print("BASE_URL:", BASE_URL)
MODEL = os.getenv("LLM_MODEL")
PRICE_IN = float(os.getenv("PRICE_PER_1K_INPUT","0"))
PRICE_OUT = float(os.getenv("PRICE_PER_1K_OUTPUT","0"))
MAX_HISTORY = 20  # itne messages se zyada history nahi rakhni

# ---------- 2. Logging ----------
logging.basicConfig(
    filename="chat.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("chatbot")

# ---------- 3. Data shape ----------
@dataclass
class Message:
    role: str      # "user" ya "assistant"
    content: str


@dataclass
class ChatState:
    history: list[Message] = field(default_factory=list)
    total_cost: float = 0.0

# ---------- 4. Streaming API call ----------
async def stream_reply(client: httpx.AsyncClient, state: ChatState) -> tuple[str, dict | None]:
    body = {
        "model": MODEL,
        "messages": [{"role": m.role, "content": m.content} for m in state.history],
        "stream": True,
        "stream_options": {"include_usage": True},  # aakhir mein tokens ka count mange
    }
    headers = {"Authorization": f"Bearer {API_KEY}"}
    parts: list[str] = []
    usage = None
    async with client.stream(
        "POST", f"{BASE_URL}/chat/completions", headers=headers, json=body
    ) as resp:
        if resp.status_code != 200:
            error_body = (await resp.aread()).decode()
            raise RuntimeError(f"API error {resp.status_code}: {error_body}")

        # Streaming mein har line aisi aati hai: "data: {...}"
        async for line in resp.aiter_lines():
            if not line.startswith("data: "):
                continue
            payload = line[len("data: "):]
            if payload == "[DONE]":
                break

            chunk = json.loads(payload)
            if chunk.get("usage"):
                usage = chunk["usage"]

            choices = chunk.get("choices") or []
            if choices:
                token = choices[0].get("delta", {}).get("content")
                if token:
                    print(token, end="", flush=True)  # lafz lafz print
                    parts.append(token)

    print()
    return "".join(parts), usage

# ---------- 5. Main loop ----------
async def main() -> None:
    if not API_KEY:
        print("LLM_API_KEY nahi mili. .env check karen.")
        sys.exit(1)

    state = ChatState()
    print("Chatbot ready. Band karne ke liye 'quit' likhen.\n")

    async with httpx.AsyncClient(timeout=60) as client:
        while True:
            user_text = input("You: ").strip()
            if user_text.lower() in {"quit", "exit"}:
                break
            if not user_text:
                continue

            state.history.append(Message("user", user_text))
            print("Bot: ", end="")

            try:
                reply, usage = await stream_reply(client, state)
            except httpx.TimeoutException:
                print("\n[timeout: dobara try karen]")
                state.history.pop()  # fail hone wala user message hata do
                continue
            except Exception as e:
                log.error("call failed: %s", e)
                print(f"\n[error: {e}]")
                state.history.pop()
                continue

            state.history.append(Message("assistant", reply))
            state.history = state.history[-MAX_HISTORY:]  # purani baatein trim

            # Tokens aur cost ka log
            if usage:
                t_in = usage.get("prompt_tokens", 0)
                t_out = usage.get("completion_tokens", 0)
                cost = t_in / 1000 * PRICE_IN + t_out / 1000 * PRICE_OUT
                state.total_cost += cost
                log.info("tokens in=%d out=%d cost=$%.6f total=$%.6f",
                         t_in, t_out, cost, state.total_cost)
            else:
                log.warning("usage data nahi aaya, tokens log nahi hue")

    print(f"\nBye! Total estimated cost: ${state.total_cost:.6f}")

if __name__ == "__main__":
    asyncio.run(main())