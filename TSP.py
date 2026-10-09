import numpy as np
import random

# --- 1. SETUP PROBLEM ---
NUM_CITIES = 10
POP_SIZE = 50
GENERATIONS = 100
MUTATION_RATE = 0.1
TOURNAMENT_SIZE = 5

# Generate random city coordinates (X, Y)
random.seed(42)
np.random.seed(42)
CITIES = {i: (random.uniform(0, 100), random.uniform(0, 100)) for i in range(NUM_CITIES)}

def calculate_distance(route):
    """Calculates total Euclidean distance of a route returning to start."""
    distance = 0
    for i in range(len(route)):
        city1 = CITIES[route[i]]
        city2 = CITIES[route[(i + 1) % len(route)]] # Wraps around to start city
        distance += np.sqrt((city1[0] - city2[0])**2 + (city1[1] - city2[1])**2)
    return distance

# --- 2. GENETIC ALGORITHM OPERATORS ---
def create_initial_population():
    """Generates a random population of routes."""
    population = []
    base_route = list(CITIES.keys())
    for _ in range(POP_SIZE):
        route = base_route.copy()
        random.shuffle(route)
        population.append(route)
    return population

def selection(population, fitnesses):
    """Tournament Selection: Pick best out of a random subset."""
    selected = random.sample(list(zip(population, fitnesses)), TOURNAMENT_SIZE)
    # Fitness is 1/distance, so higher fitness (smaller distance) wins
    selected.sort(key=lambda x: x[1], reverse=True)
    return selected[0][0]

def ordered_crossover(parent1, parent2):
    """Ordered Crossover (OX) ensures no duplicate cities in the child."""
    size = len(parent1)
    child = [-1] * size
    
    # Choose random subset from parent 1
    start, end = sorted(random.sample(range(size), 2))
    child[start:end] = parent1[start:end]
    
    # Fill remaining slots with parent 2 items in order
    p2_index = 0
    for i in range(size):
        if child[i] == -1:
            while parent2[p2_index] in child:
                p2_index += 1
            child[i] = parent2[p2_index]
            
    return child

def mutate(route):
    """Swap Mutation: Swap two random cities in the route."""
    if random.random() < MUTATION_RATE:
        idx1, idx2 = random.sample(range(len(route)), 2)
        route[idx1], route[idx2] = route[idx2], route[idx1]
    return route

# --- 3. MAIN EVOLUTIONARY LOOP ---
def run_genetic_algorithm():
    population = create_initial_population()
    
    for generation in range(GENERATIONS):
        # Calculate fitness (1 / distance)
        fitnesses = [1.0 / calculate_distance(individual) for individual in population]
        
        # Track best solution in this generation
        best_idx = np.argmax(fitnesses)
        best_distance = 1.0 / fitnesses[best_idx]
        
        if (generation + 1) % 20 == 0 or generation == 0:
            print(f"Generation {generation + 1}: Best Distance = {best_distance:.2f}")
            
        # Breed next generation
        next_population = []
        for _ in range(POP_SIZE):
            p1 = selection(population, fitnesses)
            p2 = selection(population, fitnesses)
            child = ordered_crossover(p1, p2)
            child = mutate(child)
            next_population.append(child)
            
        population = next_population

    # Output final optimal results
    final_fitnesses = [1.0 / calculate_distance(ind) for ind in population]
    best_final_idx = np.argmax(final_fitnesses)
    best_route = population[best_final_idx]
    
    print("\n--- Optimization Complete ---")
    print(f"Best Route: {best_route}")
    print(f"Final Distance: {1.0 / final_fitnesses[best_final_idx]:.2f}")

run_genetic_algorithm()