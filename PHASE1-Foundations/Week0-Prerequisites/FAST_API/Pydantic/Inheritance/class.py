class Animal:
    leg = 4
    tail = True
    attack = "Bite"

    def display(self):
        print(f"Animal has {self.leg} legs, Tail -> {self.tail}, Attack = {self.attack}")

class Loin(Animal):
    pass

cat = Loin()
cat.display() 