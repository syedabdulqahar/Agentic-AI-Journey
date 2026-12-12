class Student:
  def __init__(self, name,age,cgpa):
    self.Age:int =age
    self.Name:str =name
    self.CGPA:float =cgpa

  def __repr__(self):
    return f"Student(Age={self.Age!r}, Name={self.Name!r}, CGPA={self.CGPA} ) "

  def __eq__(self,other):
    return (self.Name,self.Age,self.CGPA) == (other.Name,other.Age,other.CGPA)

s=Student("Syed Abdul Qahar",10,3.6)
print(s)
s1=Student("Ahmed Ali Shah",22,3.3)
s2=Student("Ahmed Ali Shah",22,3.6)
print(s1==s2)
# learning the functions 
"""
  - init -> initialization
  - rep  -> representing the data in class
  - eq   -> comparing the values not the location

"""

#how data classes help 
from dataclasses import dataclass
@dataclass
class Student1:
  age :int
  name: str

a1=Student1(19,"syed abdul qahar")
a2=Student1(19,"syed abdul qahar")
print(a1==a2)
