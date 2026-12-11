import pandas as pd

# Load the dataset
data = pd.read_csv("dataset/expense_dataset.csv")

# Display dataset information
print("DATASET LOADED SUCCESSFULLY")

print("\nNumber of Rows and Columns:")
print(data.shape)

print("\nColumn Names:")
print(data.columns.tolist())

print("\nFirst 5 Records:")
print(data.head())

print("\nMissing Values:")
print(data.isnull().sum())

print("\nExpense Categories:")
print(data["category"].value_counts())
