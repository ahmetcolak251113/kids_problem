
import math

def approximate_sqrt(number):
    if number < 0:
        return "Cannot calculate square root of a negative number"
    else:
        return math.sqrt(number)

if __name__ == "__main__":
    num = float(input("Enter a number: "))
    result = approximate_sqrt(num)
    print(f"The approximate square root of {num} is {result}")
