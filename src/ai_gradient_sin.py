import math

def gradient_descent_on_sin(start, learning_rate=0.1, steps=100):
    """Minimize sin(x) using gradient descent; return each (x, sin(x))."""
    x = start
    history = []

    for _ in range(steps):
        history.append((x, math.sin(x)))
        gradient = math.cos(x)  # Derivative of sin(x)
        x -= learning_rate * gradient

    history.append((x, math.sin(x)))
    return history


history = gradient_descent_on_sin(start=0.0, learning_rate=0.1)

for step, (x, value) in enumerate(history[::20]):
    print(f"step {step * 20:3}: x={x:.4f}, sin(x)={value:.6f}")