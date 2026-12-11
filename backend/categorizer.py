from pathlib import Path
import joblib

# Path to the trained ML model
MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "expense_category_model.joblib"
)

# Load the trained model
model = joblib.load(MODEL_PATH)


def predict_category(description):

    if not description or not description.strip():
        return "Other"

    description = description.lower().strip()

    # --------------------------------
    # SHOPPING CATEGORY
    # --------------------------------
    shopping_keywords = [
        "dress",
        "clothes",
        "clothing",
        "shirt",
        "t-shirt",
        "jeans",
        "shoes",
        "shoe",
        "footwear",
        "saree",
        "bag",
        "handbag",
        "shopping",
        "apparel",
        "jacket",
        "skirt",
        "fashion",
        "buy a dress",
        "buy clothes",
        "buy shoes"
    ]

    for keyword in shopping_keywords:
        if keyword in description:
            return "Shopping"

    # --------------------------------
    # FOOD CATEGORY
    # --------------------------------
    food_keywords = [
        "food",
        "pizza",
        "burger",
        "restaurant",
        "lunch",
        "dinner",
        "breakfast",
        "snacks",
        "coffee",
        "tea",
        "juice",
        "groceries",
        "vegetables",
        "fruits",
        "milk",
        "cake",
        "biryani",
        "swiggy",
        "zomato"
    ]

    for keyword in food_keywords:
        if keyword in description:
            return "Food"

    # --------------------------------
    # TRANSPORT CATEGORY
    # --------------------------------
    transport_keywords = [
        "bus",
        "train",
        "flight",
        "taxi",
        "cab",
        "uber",
        "ola",
        "petrol",
        "diesel",
        "fuel",
        "auto",
        "travel",
        "transport"
    ]

    for keyword in transport_keywords:
        if keyword in description:
            return "Transport"

    # --------------------------------
    # ENTERTAINMENT CATEGORY
    # --------------------------------
    entertainment_keywords = [
        "movie",
        "cinema",
        "netflix",
        "spotify",
        "game",
        "gaming",
        "entertainment",
        "concert",
        "music"
    ]

    for keyword in entertainment_keywords:
        if keyword in description:
            return "Entertainment"

    # --------------------------------
    # HEALTH CATEGORY
    # --------------------------------
    health_keywords = [
        "medicine",
        "medical",
        "hospital",
        "doctor",
        "pharmacy",
        "health",
        "clinic"
    ]

    for keyword in health_keywords:
        if keyword in description:
            return "Health"

    # --------------------------------
    # EDUCATION CATEGORY
    # --------------------------------
    education_keywords = [
        "book",
        "books",
        "school",
        "college",
        "tuition",
        "course",
        "education",
        "stationery",
        "notebook",
        "pen"
    ]

    for keyword in education_keywords:
        if keyword in description:
            return "Education"

    # --------------------------------
    # ML MODEL FALLBACK
    # --------------------------------
    prediction = model.predict([description])

    return str(prediction[0])
