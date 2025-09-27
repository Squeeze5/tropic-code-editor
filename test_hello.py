# Test file for Tropic Code Editor
# This demonstrates the integrated terminal functionality

print("Hello from Tropic Code Editor! 🌴")
print("The terminal is working perfectly!")

# Test input functionality
name = input("What's your name? ")
print(f"Nice to meet you, {name}!")

# Test some calculations
numbers = [1, 2, 3, 4, 5]
total = sum(numbers)
print(f"\nSum of {numbers} = {total}")

# Test error handling
try:
    result = 10 / 2
    print(f"10 / 2 = {result}")
except Exception as e:
    print(f"Error: {e}")

print("\n✨ Terminal test completed successfully!")