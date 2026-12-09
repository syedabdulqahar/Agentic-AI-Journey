from pydantic import BaseModel,Field
class Product(BaseModel):
  name : str = Field(min_length=2)
  price : float = Field(ge=0)
  in_stock : bool = Field (default=True)
  tags : list[str] = Field(default_factory=list)
p=Product(name="Laptop",price="499.9",in_stock=True,tags=["Electronic","Computer"])
print(type(p))

