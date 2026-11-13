
import random
import math
import tkinter as tk

# ==========================================
# 1. SOLAR PANEL POWER MODEL
# ==========================================

V_MIN = 0
V_MAX = 50

def solar_power(voltage):

    peak1 = 65 * math.exp(-((voltage - 18) / 5)**2)
    peak2 = 85 * math.exp(-((voltage - 32) / 6)**2)
    peak3 = 72 * math.exp(-((voltage - 44) / 4)**2)

    return peak1 + peak2 + peak3


# ==========================================
# 2. CUCKOO SEARCH PARAMETERS
# ==========================================

N = 20
PA = 0.25
ALPHA = 0.01
LAMBDA = 1.5
MAX_ITER = 100


# ==========================================
# 3. LEVY FLIGHT
# ==========================================

def levy_flight():

    sigma = (
        math.gamma(1 + LAMBDA)
        * math.sin(math.pi * LAMBDA / 2)
        /
        (
            math.gamma((1 + LAMBDA) / 2)
            * LAMBDA
            * 2 ** ((LAMBDA - 1) / 2)
        )
    ) ** (1 / LAMBDA)

    u = random.gauss(0, sigma)
    v = random.gauss(0, 1)

    step = u / (abs(v) ** (1 / LAMBDA) + 0.000001)

    return step


# ==========================================
# 4. INITIALIZE NESTS
# ==========================================

nests = [
    random.uniform(V_MIN, V_MAX)
    for i in range(N)
]

fitness = [
    solar_power(v)
    for v in nests
]

best_index = fitness.index(max(fitness))

best_voltage = nests[best_index]
best_power = fitness[best_index]

convergence = []


# ==========================================
# 5. CUCKOO SEARCH ALGORITHM
# ==========================================

for iteration in range(MAX_ITER):

    # Generate new solutions using Levy Flight

    for i in range(N):

        step = levy_flight()

        new_voltage = nests[i] + ALPHA * step * (
            V_MAX - V_MIN
        )

        new_voltage = max(
            V_MIN,
            min(V_MAX, new_voltage)
        )

        new_power = solar_power(new_voltage)

        # Select a random nest

        j = random.randint(0, N - 1)

        # Replace if new solution is better

        if new_power > fitness[j]:

            nests[j] = new_voltage
            fitness[j] = new_power

    # Abandon worst nests

    number_abandoned = max(1, int(PA * N))

    sorted_indices = sorted(
        range(N),
        key=lambda x: fitness[x]
    )

    for i in sorted_indices[:number_abandoned]:

        new_voltage = random.uniform(
            V_MIN,
            V_MAX
        )

        nests[i] = new_voltage
        fitness[i] = solar_power(new_voltage)

    # Update best solution

    current_index = fitness.index(max(fitness))

    if fitness[current_index] > best_power:

        best_power = fitness[current_index]
        best_voltage = nests[current_index]

    convergence.append(best_power)

    print(
        "Iteration:", iteration + 1,
        "| Voltage:", round(best_voltage, 4),
        "| Power:", round(best_power, 4)
    )


# ==========================================
# 6. DISPLAY RESULTS
# ==========================================

print("\n========== FINAL RESULTS ==========")

print("Optimal Voltage:", round(best_voltage, 4), "V")
print("Maximum Power:", round(best_power, 4), "W")

print("\nOptimization completed successfully!")


# ==========================================
# 7. DRAW GRAPHS USING TKINTER
# ==========================================

root = tk.Tk()

root.title("Solar Panel Optimization - Cuckoo Search")

canvas = tk.Canvas(
    root,
    width=750,
    height=600,
    bg="white"
)

canvas.pack()


def draw_graph(data, title, x_label, y_label,
               x_start, y_start, width, height):

    canvas.create_text(
        x_start + width / 2,
        y_start - 25,
        text=title,
        font=("Arial", 13, "bold")
    )

    canvas.create_line(
        x_start,
        y_start,
        x_start,
        y_start + height
    )

    canvas.create_line(
        x_start,
        y_start + height,
        x_start + width,
        y_start + height
    )

    max_value = max(data) * 1.1
    min_value = min(data) if "Convergence" in title else 0

    if max_value == min_value:
        max_value += 1

    points = []

    for i in range(len(data)):

        x = x_start + (i / (len(data) - 1)) * width

        y = y_start + height - (
            (data[i] - min_value)
            / (max_value - min_value)
        ) * height

        points.extend([x, y])

    canvas.create_line(
        points,
        fill="blue",
        width=2
    )

    canvas.create_text(
        x_start + width / 2,
        y_start + height + 20,
        text=x_label
    )

    canvas.create_text(
        x_start - 35,
        y_start + height / 2,
        text=y_label,
        angle=90
    )


# P-V Curve

voltages = [
    i * 0.1 for i in range(501)
]

powers = [
    solar_power(v) for v in voltages
]

# Draw P-V curve with optimal point

draw_graph(
    powers,
    "Solar Panel P-V Characteristic",
    "Voltage (V)",
    "Power (W)",
    80, 70, 580, 180
)

# Draw optimal point on P-V graph

x = 80 + (best_voltage / V_MAX) * 580

y = 70 + 180 - (
    best_power / (max(powers) * 1.1)
) * 180

canvas.create_oval(
    x - 5, y - 5,
    x + 5, y + 5,
    fill="red"
)

# Convergence curve

draw_graph(
    convergence,
    "Cuckoo Search Convergence",
    "Iterations",
    "Best Power (W)",
    80, 370, 580, 150
)

canvas.create_text(
    375,
    555,
    text="Optimal Voltage: %.2f V | Maximum Power: %.2f W"
    % (best_voltage, best_power),
    font=("Arial", 11, "bold")
)

root.mainloop()
