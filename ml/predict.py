from pathlib import Path
import joblib

# Get the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Location of the trained model
MODEL_PATH = BASE_DIR / "models" / "expense_category_model.joblib"

# Load the trained model
model = joblib.load(MODEL_PATH)


def predict_category(description):
    """
    Predict the expense category from its description.
    """

    description = description.strip()

    if not description:
        return "Please enter an expense description."

    prediction = model.predict([description])

    return prediction[0]


if __name__ == "__main__":

    print("\n===== Spendora Expense Categorizer =====")

    while True:
        description = input(
            "\nEnter expense description (or type 'exit'): "
        )

        if description.lower() == "exit":
            print("Exiting Spendora Categorizer...")
            break

        category = predict_category(description)

        print("Predicted Category:", category)
