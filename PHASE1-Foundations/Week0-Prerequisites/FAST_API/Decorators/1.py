# Extending of function is done by decorators
# we wrap the base function with the new function and return it in decorator

"""
  we have icecream shop
  - customer might or might not need sprinkles in the icecream
  - base function would be icecream
  - later on we can decorate it with sprinkles if customer demands it

"""


#base function

""" wihtout wrapper function
def sprinkles(func):
  print("* Added the sprinkles * ")
  func()
  
@sprinkles
def ice_cream():
  print("Here is your ICECREAM")
"""

#wihtout wrapper function
def sprinkles(func):
 def wrapper(*args,**kwargs):
  print("* Added the sprinkles * ")
  func(*args,**kwargs)
 return wrapper
def fudge(func):
 def wrapper(*args,**kwargs):
  print("* Added Fudge *")
  func(*args,**kwargs)
 return wrapper

@sprinkles
@fudge
def ice_cream(flavor):
  print(f"Here is your {flavor}  ICECREAM")
ice_cream("Vanilla")