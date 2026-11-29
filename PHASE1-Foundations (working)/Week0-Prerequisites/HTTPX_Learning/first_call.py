import httpx

response = httpx.get("https://jsonplaceholder.typicode.com/todos/1")
data=response.json()
print(f"Data Type : {type(data)}")
print(data["title"])