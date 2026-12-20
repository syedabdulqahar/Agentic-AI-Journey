import os,sys,logging,asyncio,httpx,json
from dotenv import load_dotenv
from dataclasses import dataclass,field

load_dotenv() #importing environment variables
API_KEY = os.getenv("LLM_API_KEY")       
BASE_URL = os.getenv("LLM_BASE_URL")     
MODEL = os.getenv("LLM_MODEL")           
PRICE_IN = float(os.getenv("PRICE_PER_1K_INPUT", "0"))   # Cost per 1000 input tokens; defaults to 0 if missing
PRICE_OUT = float(os.getenv("PRICE_PER_1K_OUTPUT", "0")) # Cost per 1000 output tokens; defaults to 0 if missing
MAX_HISTORY = 20 


# data containers
@dataclass
class Message:
  role:str
  content:str

@dataclass
class ChatState:
  history: list[Message] =field(default_factory=list)
  total_tokens:float = 0.0

# loggin
logging.basicConfig(
  filename="chat.log",
  level= logging.INFO,
  format="%(asctime)s%(levelname)s%(message)s"
)
log =logging.getLogger("chatbot")

async def stream_reply(client:httpx.AsyncClient , state: ChatState):
  body={
    "model" : MODEL,
    "messages" : [{"role": m.role,"content": m.content} for m in state.history],
    "stream" : True,
    "stream_options" : {"include_usage" : True}
  }
  headers= {"Authentication" : f"Bearer {API_KEY}"}
  parts :list[str]  =[]
  usage =None

  async with client.stream(
    "POST", f"{BASE_URL}/chat/completions" ,headers=headers, json=body 
  ) as resp:
    if resp != 200:
      error_body=(await resp.aread()).decode()
      raise RuntimeError(f"Runtime Error : {error_body}")
    async for line in resp.aiter_lines():
      if not line.startswith("data : "):
        continue
      payload = line[len("data : "):]
      if payload == "[DONE]":
        break
      chunk = json.loads(payload)
      if chunk.get("usage"):
        usage=chunk["usage"]
      choices = chunk.get("choices") or []
      if choices:
        token = choices[0].get("delta",{}).get("content")
        if token:
          print(token,end="",flush=True)
          parts.append(token)
  print()
  return "".join(parts), usage

async def main():
  print("------------  CLI CHATBOT")
  state=ChatState()
  if not API_KEY:
    print("No API KEY found")
    sys.exit(1)
  print("for quiting you can enter : quit | exit")
  async with httpx.AsyncClient(timeout=60) as client: 
    while True:
      user_text =input("-YOU : ").strip()
      if not user_text:
        continue
      if user_text.lower() in {'quit' , 'exit'}:
        break
      state.history.append(Message("user",user_text))
      print("-BOT : ")
      try :
        reply =await stream_reply(client,state)
      except TimeoutError as e:
        print("Timeout Error : ",e )