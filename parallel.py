
from concurrent.futures import ThreadPoolExecutor

roads = {
    "North": [1, 1, 1, 0, 1, 0, 0, 0],
    "South": [1, 0, 1, 1, 1, 1, 0, 0],
    "East":  [1, 1, 1, 1, 1, 0, 1, 0],
    "West":  [1, 0, 0, 0, 0, 0, 0, 0]
}

MIN_TIME = 10
MAX_TIME = 60

# Calculate traffic density
def calculate_density(item):
    name, cells = item
    density = sum(cells) / len(cells) * 100
    return name, density

# Update cells using cellular rules
def update_road(item):
    name, cells, green = item
    new_cells = [0] * len(cells)

    for i in range(len(cells)):
        if cells[i] == 1:
            if i == len(cells) - 1 and green:
                continue
            if (i < len(cells) - 1 and cells[i+1] == 0
                and not (i+1 == len(cells)-1 and not green)):
                new_cells[i+1] = 1
            else:
                new_cells[i] = 1

    return name, new_cells

# Run parallel traffic management
with ThreadPoolExecutor(max_workers=4) as executor:

    for cycle in range(3):
        print("\nTRAFFIC CYCLE", cycle + 1)

        density = dict(executor.map(
            calculate_density, roads.items()))

        for road, value in density.items():
            print(road, "Density:", round(value, 2), "%")

        # Select road with highest density
        green_road = max(density, key=density.get)

        # Calculate green signal time
        green_time = MIN_TIME + (
            (MAX_TIME - MIN_TIME) * density[green_road] / 100
        )

        print("GREEN SIGNAL:", green_road)
        print("GREEN TIME:", round(green_time, 2), "seconds")

        tasks = [
            (name, cells, name == green_road)
            for name, cells in roads.items()
        ]

        results = executor.map(update_road, tasks)
        roads = dict(results)

        print("UPDATED ROAD STATES:")
        for name, cells in roads.items():
            print(name, ":", cells)

print("\nTRAFFIC MANAGEMENT COMPLETED")
