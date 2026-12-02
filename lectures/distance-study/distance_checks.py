"""Feedback for the throwing-distance exercises."""

import numpy as np
from sklearn.metrics import root_mean_squared_error


def check_tree_score(tree, score, X_train, X_test, y_train, y_test):
    """Return a verified held-out RMSE or explain what to try next."""
    if score is None:
        print("Enter your three lines in Exercise 2B, then run the starter and this check.")
        return None
    if not hasattr(tree, "tree_"):
        print("Fit your decision tree on the training throws before scoring it.")
        return None

    # Accept scores rounded to two decimal places.
    test_score = root_mean_squared_error(y_test, tree.predict(X_test))
    if np.isclose(score, test_score, atol=.005, rtol=0):
        print(f"Correct: your RMSE matches the {len(y_test)} held-out throws ({score:.2f} yd).")
        return score

    train_score = root_mean_squared_error(y_train, tree.predict(X_train))
    if np.isclose(score, train_score, atol=.005, rtol=0):
        print(f"Your RMSE matches the {len(y_train)} training throws. Keep the fitted tree, "
              "predict on X_test, and score those predictions against y_test.")
    else:
        print("Check your RMSE: pair each X_test prediction with its y_test distance in the "
              "same order, then take the root mean squared error.")
    return None
