import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from sklearn.tree import DecisionTreeRegressor

# Sample dataset
X = np.array([[1], [2], [3], [4], [5], [6], [7], [8], [9], [10]])
y = np.array([2, 4, 5, 4, 5, 7, 8, 9, 10, 12])

# Split data: first 7 for training, last 3 for testing
X_train, X_test = X[:7], X[7:]
y_train, y_test = y[:7], y[7:]

# Model 1: Linear Regression
linear_model = LinearRegression()
linear_model.fit(X_train, y_train)

# Model 2: Deep Decision Tree
tree_model = DecisionTreeRegressor(max_depth=None, random_state=42)
tree_model.fit(X_train, y_train)

# Predictions and errors
models = {
    "Linear Regression": linear_model,
    "Decision Tree": tree_model,
}

for name, model in models.items():
    train_predictions = model.predict(X_train)
    test_predictions = model.predict(X_test)

    train_error = mean_squared_error(y_train, train_predictions)
    test_error = mean_squared_error(y_test, test_predictions)

    print(f"\n{name}")
    print(f"Training MSE: {train_error:.2f}")
    print(f"Testing MSE: {test_error:.2f}")
