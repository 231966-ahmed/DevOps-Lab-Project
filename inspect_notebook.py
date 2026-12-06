
import json

notebook_path = "DevOps_ProjectMaking_Enhancing_Transparency_in_Artificial_Intelligence.ipynb"

with open(notebook_path, "r", encoding="utf-8") as file:
    notebook = json.load(file)

print("Searching for model-saving code...\n")

for index, cell in enumerate(notebook["cells"]):
    source = "".join(cell.get("source", []))

    keywords = [
        "pickle.dump",
        "pickle.load",
        "joblib.dump",
        "joblib.load",
        "save_model",
        "cic_iot_multiclass_models"
    ]

    if any(word in source.lower() for word in keywords):
        print(f"\n--- Cell {index} ---")
        print(source)
