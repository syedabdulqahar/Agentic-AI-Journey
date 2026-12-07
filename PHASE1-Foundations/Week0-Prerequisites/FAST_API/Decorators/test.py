"""
Write a decorator called log_call that does the following:

Prints the function's name and the arguments it was called with, before the function runs.
Runs the function and returns its result unchanged.
Prints how long the call took, in seconds, rounded to 4 decimal places, after the function finishes.
"""
import time
def log_call(func):
  def wrapper(*args,**kwargs):
     print(f"* Running {func.__name__} Args = {args} , kwargs = {kwargs}")
     start = time.perf_counter()
     result = func(*args,**kwargs)
     end = time.perf_counter()
     print(f"Total time taken by {func.__name__} is  {end - start:.4f} seconds")
     return result
  return wrapper


@log_call
def power_sum(base, *exponents, scale=1):
    print( scale * sum(base ** e for e in exponents))
power_sum(2, 1, 2, 3, scale=10)
