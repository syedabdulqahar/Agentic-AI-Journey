from pydantic import BaseModel, Field

class Person(BaseModel):
  name :str
  age : int 
  email : str | None = Field(default=None)
p = Person(name= "Syed Abdul Qahar" , age= 23)
print(p)

try : 
  p=Person(name ="Noor ul Ain", age = "twenty")
except Exception as e:
  print(f"Error : [{e}]")