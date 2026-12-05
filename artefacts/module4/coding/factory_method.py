from abc import ABC, abstractmethod
class Car(ABC):
    @abstractmethod
    def drive(self):
        pass

class Sedan(Car):
    def drive(self):
        return "Driving a Sedan"

class CarFactory(ABC):
    @abstractmethod
    def create_car(self):
        pass

class SedanFactory(CarFactory):
    def create_car(self):
        return Sedan()

def manufacture(factory):
    car = factory.create_car()
    return car.drive()

print(manufacture(SedanFactory()))