
import pickle

MODEL_PATH = "cic_iot_multiclass_models.pkl"

print("Loading saved model...")

with open(MODEL_PATH, "rb") as file:
    models = pickle.load(file)

print("\nModel loaded successfully!")
print("\nAvailable objects:")

for key, value in models.items():
    print(f"{key}: {type(value)}")

print("\nFeature count:")

if "feature_names" in models:
    print(len(models["feature_names"]))

print("\nModel inspection completed.")
