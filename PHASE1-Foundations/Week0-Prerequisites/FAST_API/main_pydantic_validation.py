#Build a /health and a POST endpoint that validates a body

from fastapi import FastAPI
from pydantic import BaseModel , Field
app=FastAPI(title="Qahar's First API")
@app.get("/health")
def Health():
  return {
    "status" : "ok"
  }
class Message(BaseModel):
  user: str =Field(max_length=20)
  phone: int =Field(min_length=11)
@app.post("/messages")
def create_messages(msg : Message):
  return {
   "recieved" : True,
   "User": msg.user,
   "Phone_Number" : msg.phone 
  }
#redo it
