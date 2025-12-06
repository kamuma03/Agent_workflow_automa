# tool_name: fibonacci_number
def calculate_fibonacci_number(n):
    """
    Calculates the nth Fibonacci number.

    Args:
      n: The index of the Fibonacci number to calculate (starting from 0).

    Returns:
      The nth Fibonacci number.
    """
    if n <= 1:
        return n
    else:
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b

def fibonacci_number():
    """
    Calculates the 10th Fibonacci number and prints it.
    """
    n = 10
    result = calculate_fibonacci_number(n)
    return result

if __name__ == "__main__":
    print(fibonacci_number())