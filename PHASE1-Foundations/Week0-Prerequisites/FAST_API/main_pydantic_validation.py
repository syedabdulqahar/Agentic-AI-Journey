from fastapi import FastAPI
from pydantic import BaseModel , Field

app=FastAPI(title="Qahar's First API")
class Message(BaseModel):
  user : str =Field(min_length=2)
  text : str = Field(max_length=20)



@app.get("/health")
def Health():
  return {
    "status" : "ok"
  }

@app.post("/messages")
def createmessage(message:Message):
  return{
    "recieved":True,
    "User": message.user,
    "Text" : message.text
  }