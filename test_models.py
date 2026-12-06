
import pickle
import xgboost as xgb

print("Loading model data...")

with open("other_model_data.pkl", "rb") as file:
    other_data = pickle.load(file)

print("Random Forest loaded successfully!")
print("Label Encoder loaded successfully!")

print("\nLoading XGBoost model...")

xgb_model = xgb.XGBClassifier()
xgb_model.load_model("xgboost_model.json")

print("XGBoost loaded successfully!")

print("\nModel verification:")
print("Random Forest:", type(other_data["random_forest"]))
print("XGBoost:", type(xgb_model))
print("Label Encoder:", type(other_data["label_encoder"]))
print("Number of features:", len(other_data["feature_names"]))
print("Number of classes:", len(other_data["label_encoder"].classes_))

print("\nAll models loaded successfully!")
