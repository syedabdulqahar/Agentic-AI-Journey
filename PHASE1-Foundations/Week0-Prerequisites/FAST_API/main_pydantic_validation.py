from fastapi import FastAPI

from pydantic import BaseModel, Field

app =FastAPI()


app = FastAPI(title="My First API")
@app.post("/docs/messages") 

class Message(BaseModel):
    user: str = Field(min_length=1)
    text: str = Field(min_length=1, max_length=500)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/messages", status_code=201)
def create_message(msg: Message):
    return {
        "received": True,
        "user": msg.user,
        "length": len(msg.text),
    }