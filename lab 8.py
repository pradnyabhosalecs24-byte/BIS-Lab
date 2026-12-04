
import random
import math

# Electricity tariff for each hour (Rs/kWh)
tariff = [
    4, 4, 4, 4, 4, 4, 6, 6,
    7, 8, 8, 8, 8, 8, 8, 8,
    8, 10, 12, 12, 12, 10, 7, 6
]

# Appliance details: name, power (kW), required hours, available hours
appliances = [
    ("Fans", 0.5, 6, list(range(7, 23))),
    ("Lights", 0.3, 4, list(range(7, 23))),
    ("Computers", 1.0, 5, list(range(8, 20))),
    ("AC", 2.0, 3, list(range(10, 21))),
    ("Projector", 0.25, 2, list(range(9, 18)))
]

# GEP parameters
HEAD = 5
TAIL = 6
POP_SIZE = 40
GENERATIONS = 60

FUNCTIONS = ["+", "-", "*", "/"]
TERMINALS = ["T", "H"]
SYMBOLS = FUNCTIONS + TERMINALS


# Generate a valid GEP chromosome
def create_chromosome():
    head = [random.choice(SYMBOLS) for _ in range(HEAD)]
    tail = [random.choice(TERMINALS) for _ in range(TAIL)]
    return head + tail


# Decode chromosome into an expression tree
def decode(gene):
    def build(i):
        token = gene[i]
        i += 1

        if token in FUNCTIONS:
            left, i = build(i)
            right, i = build(i)
            return "(" + left + token + right + ")", i

        return token, i

    return build(0)[0]


# Evaluate the GEP expression
def evaluate(gene, T, H):
    def calculate(i):
        token = gene[i]
        i += 1

        if token not in FUNCTIONS:
            return (T if token == "T" else H), i

        a, i = calculate(i)
        b, i = calculate(i)

        if token == "+":
            value = a + b
        elif token == "-":
            value = a - b
        elif token == "*":
            value = a * b
        else:
            value = a / b if abs(b) > 0.00001 else a

        return max(-1000000, min(1000000, value)), i

    return calculate(0)[0]


# Generate appliance schedule using expression
def make_schedule(gene):
    schedule = {}
    total_cost = 0

    for name, power, required, hours in appliances:
        ranked = sorted(
            hours,
            key=lambda h: (
                evaluate(gene, tariff[h], h / 23), h
            )
        )

        selected = sorted(ranked[:required])
        schedule[name] = selected

        total_cost += sum(
            power * tariff[h] for h in selected
        )

    return schedule, total_cost


# Fitness function: maximize fitness, minimize cost
def fitness(gene):
    _, cost = make_schedule(gene)
    return 1 / (1 + cost)


# Mutation operation
def mutation(gene):
    child = gene[:]
    i = random.randrange(len(child))

    if i < HEAD:
        child[i] = random.choice(SYMBOLS)
    else:
        child[i] = random.choice(TERMINALS)

    return child


# Recombination operation
def crossover(a, b):
    point = random.randint(1, len(a) - 1)
    return a[:point] + b[point:]


# Initialize population
random.seed(42)

population = [create_chromosome() for _ in range(POP_SIZE)]

# Include a tariff-based expression as an initial candidate
population[0][0] = "T"

best_gene = population[0][:]

# GEP evolution
for generation in range(GENERATIONS):

    population.sort(key=fitness, reverse=True)

    if fitness(population[0]) > fitness(best_gene):
        best_gene = population[0][:]

    new_population = population[:4]

    while len(new_population) < POP_SIZE:
        p1, p2 = random.sample(population[:15], 2)

        child = crossover(p1, p2)

        if random.random() < 0.3:
            child = mutation(child)

        new_population.append(child)

    population = new_population

# Display final results
schedule, optimized_cost = make_schedule(best_gene)

# Calculate original schedule cost
original_cost = 0

for name, power, required, hours in appliances:
    selected = hours[:required]
    original_cost += sum(power * tariff[h] for h in selected)

print("\nELECTRICITY CONSUMPTION OPTIMIZATION")
print("------------------------------------")

print("Best GEP Expression:", decode(best_gene))

print("\nOptimized Appliance Schedule")

total_energy = 0

for name, power, required, hours in appliances:
    selected = schedule[name]
    energy = power * len(selected)
    total_energy += energy

    print(name, ":", selected)
    print("  Energy:", round(energy, 2), "kWh")

print("\nOriginal Electricity Cost: Rs.", round(original_cost, 2))
print("Optimized Electricity Cost: Rs.", round(optimized_cost, 2))
print("Total Energy Consumption:", round(total_energy, 2), "kWh")
print("Money Saved: Rs.", round(original_cost - optimized_cost, 2))
print("Best Fitness:", round(fitness(best_gene), 6))
