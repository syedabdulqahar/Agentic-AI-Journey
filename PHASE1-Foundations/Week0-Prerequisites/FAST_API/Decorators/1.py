# Extending of function is done by decorators
# we wrap the base function with the new function and return it in decorator

"""
  we have icecream shop
  - customer might or might not need sprinkles in the icecream
  - base function would be icecream
  - later on we can decorate it with sprinkles if customer demands it

"""
def sprinkles(func):
  def wrapper(*args):
    print("- Added Sprikles ")
    func(*args)
  return wrapper
def fudge(func):
  def wrapper(*args):
    print("* Added Fudge !")
    func(*args)
  return wrapper

@sprinkles
@fudge
def icecream(flavor):
  print(f" * Here is you icecrea of {flavor} flavor")

icecream('Vanila')