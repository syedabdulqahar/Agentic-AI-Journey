import httpx
data = httpx.get("https://api.github.com/users/octocat")
print(f"Status : {data.status_code}")
Displayed_Data=data.json()
for k,v in Displayed_Data.items():
  print(k,v)
"""
Create github_user.py and do this with https://api.github.com/users/octocat:

Send a GET request.
Print the status code.
Print the whole dict and read it.
Pick one field (such as name or public_repos) and print only that.

"""