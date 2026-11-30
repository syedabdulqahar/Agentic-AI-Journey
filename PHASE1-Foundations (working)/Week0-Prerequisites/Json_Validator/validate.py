import json
try :
  with open("PHASE1-Foundations (working)/Week0-Prerequisites/Json_Validator/users.json") as f:
    data = json.load(f)
  Error=[]
  Correct=[]
  Keys=['name','age','email']
  print("Printing Records")
  for i in data:
    print(i)
  print('\n')
  for i,record in enumerate(data): #data is list
    #i -> count and record -> dict/str
    if not isinstance(record,dict):
      Error.append(f"{i} record should be a dictionary ")
    else:
      name=record.get('name')
      age=record.get("age")
      email=record.get("email")
      #checking existence of keys 
      for k in Keys:
        if k not in record:
          Error.append(f"{i} record : {k} is missing ")
          continue
      #Validating None and empty values
      if name == "" or name is None:
        Error.append(f"{i} record : Name -> {name} should not be empty")
      if age is None:
        Error.append(f"{i} record : Age -> {age} should not be empty")
      if email is None:
        Error.append(f"{i} record : Email -> {email} should  not be null")


      #Validating Datatypes of Record Keys and values
      if not isinstance(name,str):
        Error.append(f"{i} record : Name -> {name} should be a str not {type(name)}")
      if  isinstance(age,str):
        Error.append(f"{i} record : Age -> {age} should be a Int not {type(name)}")
      if not isinstance(email,str):
        Error.append(f"{i} record : Email -> {email} should be a str not {type(email)}")



      if isinstance(age,int) and (0 <age >120):
        Error.append(f"{i} record : Age -> {age} should be between 0 - 120")
      if isinstance(email,str) and "@" not in email:
        Error.append(f"{i} record : Email -> {email} should contain '@' ")
      else :
        if isinstance(name,str) and isinstance(age,int) and (0<age<120) and isinstance(email,str) and '@' in email and age is not None and name != "" :
          Correct.append(f"{i} record : Name -> {name} | Age : {age} | Email : {email}")
  print("Errors in 'users.json' file : \n")
  for i in Error:
    print(i)

  print("\nCorrect Record in 'users.json' file : \n")
  for i in Correct:
    print(i)

  print(f"\nTotal Records : {len(data)} | Correct : {len(Correct)} | Errors : {len(Error)}")
except FileNotFoundError :
  print("File Does not exist")