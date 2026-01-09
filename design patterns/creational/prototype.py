'''
Example 1
class Employee:
    def __init__(self,name : str,role: str):
        self.name = name
        self.role = role
    def clone(self):
        return Employee(self.name,self.role)
    def __str__(self):
        return f"employee --- name:{self.name}, role:{self.role}"
if __name__=="__main__":
    emp1 = Employee("Malavika","Developer")
    emp2 = emp1.clone()
    emp2.name = "Avika"
    emp2.role = "Data Analyst"
    print(emp1)
    print(emp2)
'''
'''    
Example 2
class Address:
    def __init__(self, city: str):
        self.city = city

    def __str__(self):
        return f"Address(city={self.city})"

class Employee:
    def __init__(self, name: str, address: Address):
        self.name = name
        self.address = address

    def clone(self):
        new_address = Address(self.address.city)
        return Employee(self.name, new_address)

    def __str__(self):
        return f"Employee --- name={self.name}, address={self.address}"

# Test the prototype
if __name__ == "__main__":
    emp1 = Employee("Malavika", Address("NY"))
    print("Original:", emp1)
    emp2 = emp1.clone()
    emp2.name = "Avika"
    emp2.address.city = "NJ"
    print("Cloned:", emp2)
    print("Original after clone:", emp1) '''