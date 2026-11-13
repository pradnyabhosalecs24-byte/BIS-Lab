import numpy as np
import pandas as pd

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

# -----------------------------------
# 1. CREATE HEALTHCARE DATASET
# -----------------------------------

X, y = make_classification(
    n_samples=500,
    n_features=8,
    n_informative=5,
    n_redundant=1,
    n_classes=2,
    random_state=42
)

features = [
    "Pregnancies", "Glucose", "BloodPressure",
    "SkinThickness", "Insulin", "BMI",
    "DiabetesPedigree", "Age"
]

X = pd.DataFrame(X, columns=features)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -----------------------------------
# 2. FITNESS FUNCTION
# -----------------------------------

def fitness(position):

    selected = (1 / (1 + np.exp(-np.clip(position, -60, 60))) > 0.5)

    if np.sum(selected) == 0:
        selected[np.argmax(position)] = True

    model = make_pipeline(
        SimpleImputer(strategy="median"),
        RandomForestClassifier(n_estimators=50, random_state=42)
    )

    model.fit(X_train.loc[:, selected], y_train)

    prediction = model.predict(X_test.loc[:, selected])

    error = 1 - accuracy_score(y_test, prediction)

    penalty = 0.01 * (np.sum(selected) / len(features))

    return error + penalty, selected


# -----------------------------------
# 3. INITIALIZE GREY WOLF POPULATION
# -----------------------------------

wolves = np.random.uniform(-2, 2, (10, 8))

alpha_pos = np.zeros(8)
beta_pos = np.zeros(8)
delta_pos = np.zeros(8)

alpha_score = float("inf")
beta_score = float("inf")
delta_score = float("inf")

iterations = 20

# -----------------------------------
# 4. GREY WOLF OPTIMIZER
# -----------------------------------

print("\nHEALTHCARE USING GREY WOLF OPTIMIZER")
print("-------------------------------------")

for iteration in range(iterations):

    for wolf in wolves:

        score, selected = fitness(wolf)

        if score < alpha_score:
            delta_score = beta_score
            delta_pos = beta_pos.copy()

            beta_score = alpha_score
            beta_pos = alpha_pos.copy()

            alpha_score = score
            alpha_pos = wolf.copy()

        elif score < beta_score:
            delta_score = beta_score
            delta_pos = delta_pos.copy()

            beta_score = score
            beta_pos = wolf.copy()

        elif score < delta_score:
            delta_score = score
            delta_pos = wolf.copy()

    a = 2 - iteration * (2 / iterations)

    for i in range(len(wolves)):

        for j in range(8):

            positions = []

            for leader in [alpha_pos, beta_pos, delta_pos]:

                r1 = np.random.random()
                r2 = np.random.random()

                A = 2 * a * r1 - a
                C = 2 * r2

                D = abs(C * leader[j] - wolves[i][j])

                positions.append(leader[j] - A * D)

            wolves[i][j] = sum(positions) / 3

    wolves = np.clip(wolves, -6, 6)

    print("Iteration", iteration + 1,
          "Best Fitness:", round(alpha_score, 4))


# -----------------------------------
# 5. SELECT BEST FEATURES
# -----------------------------------

best_fitness, selected = fitness(alpha_pos)

selected_features = [
    features[i] for i in range(8) if selected[i]
]

print("\nBEST FEATURES SELECTED:")
for feature in selected_features:
    print(feature)

# -----------------------------------
# 6. TRAIN FINAL MODEL
# -----------------------------------

model = make_pipeline(
    SimpleImputer(strategy="median"),
    RandomForestClassifier(n_estimators=100, random_state=42)
)

model.fit(X_train[selected_features], y_train)

# -----------------------------------
# 7. MODEL ACCURACY
# -----------------------------------

predictions = model.predict(X_test[selected_features])

accuracy = accuracy_score(y_test, predictions)

print("\nMODEL ACCURACY:", round(accuracy * 100, 2), "%")

print("\nCLASSIFICATION REPORT:")
print(classification_report(y_test, predictions))

# -----------------------------------
# 8. PATIENT HEALTH INPUT
# -----------------------------------

print("\nENTER PATIENT HEALTH DETAILS")

patient = []

for feature in features:
    value = float(input("Enter " + feature + ": "))
    patient.append(value)

patient_data = pd.DataFrame([patient], columns=features)

patient_selected = patient_data[selected_features]

result = model.predict(patient_selected)[0]

# -----------------------------------
# 9. DISPLAY PREDICTION
# -----------------------------------

print("\n========== HEALTHCARE RESULT ==========")

if result == 1:
    print("Prediction: Diabetes Positive")
else:
    print("Prediction: Diabetes Negative")

print("Selected Features:", selected_features)

print("\nNote: Educational demonstration only.")
print("This result is not a medical diagnosis.")

