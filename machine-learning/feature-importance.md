
# Feature Importance

**Feature importance** is a concept in machine learning (ML) that helps us understand and quantify the impact of 
different **features** on the predictions made by a model. It allows us to identify which features are more 
influential in contributing to the model's performance and predictions.  

Too often students will create a model, provide some accuracy scores and then move on to other topics. This is a travesty
because understanding the model (how it makes its predictions) is important. To illustrate this point, this page will review 
a few models, show their predictions, and then explore how the features impact the predictions.

Once a feature's importance is known, a Data Scientist can choose to take several actions:  
* make conclusions about features (obvious)  
* eliminate a feature from the set of features (because it is so small)   
* do a deeper dive study on select features   
    * Example: a _fairness_ analysis (see classification study)  

There are several techniques to measure _feature importance_. This page covers three of them:

| | Linear `model.coef_` | Tree `model.feature_importances_` | Permutation importance |
|---|---|---|---|
| Works with | Linear models | Tree models | Any model |
| What it means | Change in the prediction for **+1 unit** of the feature | Share of the error removed by splits on the feature | Drop in the model's score when the feature is shuffled |
| Has a direction (+/−)? | Yes | No, always ≥ 0 | No |
| Adds up to | One row's prediction: intercept + Σ (coef × that row's value) | 1.0 for the whole model | Nothing in particular |
| Changes if you change units? | **Yes** | No | No |

:::{note} External Resources
* [Scikit Learn Permutation Feature Importance](https://scikit-learn.org/stable/modules/permutation_importance.html)  
* [Best Practice to Calculate and Interpret Model Feature Importance](https://towardsdatascience.com/best-practice-to-calculate-and-interpret-model-feature-importance-14f0e11ee660/)  
* [Feature Importance in Machine Learning, Explained](https://towardsdatascience.com/feature-importance-in-machine-learning-explained-443e35b1b284/)
* [MSE Explained](https://datagy.io/mean-squared-error-python/)  
* [Linear Regression in Python](https://realpython.com/linear-regression-in-python/)  
* [Random Forest Classifier](https://www.datacamp.com/tutorial/random-forests-classifier-python)  
* [Scikit Learn: Decision Tree Feature Importances](https://scikit-learn.org/stable/auto_examples/ensemble/plot_forest_importances.html)
:::

:::{note} Imports
```python
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance
from sklearn.metrics import accuracy_score
```
:::


## Coefficient Magnitudes (Linear Models)
In linear regression and other linear models, the magnitude of the coefficients assigned to each feature gives an indication of its importance. Larger absolute coefficients imply stronger impact on the output variable, **as long as the features are measured in similar units** (see *Watch the Units* below).

::::{tab-set}
:::{tab-item} Code
```python
# Split the data into training and testing sets
train_f, test_f, train_l, test_l = train_test_split(features, labels, test_size=0.2)

# Initialize the Linear Regression model
model = LinearRegression()

# Fit the model to the training data which calculates model's coefficients
model.fit(train_f, train_l)

# Put the feature names and coefficients in a table,
# sorted from largest to smallest while ignoring the sign (key=abs)
coef_df = pd.DataFrame({"feature": features.columns, "coef": model.coef_})
coef_df = coef_df.sort_values("coef", key=abs, ascending=False)
print(coef_df)
```

:::
:::{tab-item} Explanation
The following is how to interpret coefficient magnitudes for feature importance:

**Coefficient Magnitude:** The magnitude of the coefficient reflects the strength and direction of its influence on the target variable. A larger coefficient magnitude (positive or negative) indicates that the feature has a greater influence.

1. A positive coefficient suggests that an increase in the value of the feature will result in an increase in the model's output. This signifies that the feature has a positive linear connection with the target variable.

2. A negative coefficient indicates that an increase in the value of the feature will result in a decrease in the model's output. This shows a negative linear relationship between the feature and the label.

**Magnitude Comparison:** By comparing the magnitudes of coefficients across different features, you can rank features based on their relative importance. Features with larger absolute coefficients are generally considered more important in influencing the model's predictions.

:::
:::{tab-item} Watch the Units
A coefficient means "change in the prediction for **one unit** of this feature," so its size depends on what one unit is.

Suppose a model predicts a test score from `Hours_Slept` and learns a coefficient of 6 (six points per hour). If we measure the same sleep in **minutes**, the coefficient becomes 6 / 60 = 0.1. The students and scores didn't change and sleep is just as important, but its coefficient is now 60 times smaller.

So a feature measured in small units (minutes, dollars, single problems) can have a tiny coefficient and still matter a lot. Two fairer comparisons:

* **Typical effect:** multiply each coefficient by the feature's standard deviation. This answers "how much does a *typical* change in this feature move the prediction?"
  ```python
  coef_df["typical_effect"] = coef_df["coef"] * features.std()[coef_df["feature"]].values
  ```
* **Scale first:** use `StandardScaler` so every feature is measured in standard deviations before fitting. Then the raw coefficients can be compared directly.

This also matters for **recursive feature elimination (RFE)**. With `LinearRegression`, RFE removes the feature with the smallest raw coefficient at each step, so it can remove an important feature just because that feature uses small units.

A coefficient near 0 means "no **straight-line** relationship." A feature can still matter a lot if its relationship with the label is curved.
:::
::::

## Tree Feature Importances (Decision Trees)
A decision tree learns a sequence of yes/no questions, like `elevation <= 30.5`. When the tree is built, each split is chosen to make the predictions as accurate as possible:
* a `DecisionTreeRegressor` picks the split that most reduces the **squared error** (MSE)
* a `DecisionTreeClassifier` picks the split that most reduces the **impurity** (how mixed the classes are in each group)

After fitting, `model.feature_importances_` adds up how much error (or impurity) each feature's splits removed, weighted by how many samples reached that split, then divides by the total.

::::{tab-set}
:::{tab-item} Code
```python
# Split the data into training and testing sets
train_f, test_f, train_l, test_l = train_test_split(features, labels, test_size=0.2)

# Create and fit a decision tree. max_depth limits the number of questions in a row.
model = DecisionTreeRegressor(max_depth=4, random_state=42)
model.fit(train_f, train_l)

# Put the feature names and importances in a table, sorted largest to smallest
imp_df = pd.DataFrame({"feature": features.columns, "importance": model.feature_importances_})
imp_df = imp_df.sort_values("importance", ascending=False)
print(imp_df)

# The importances always add up to 1
print("Total:", model.feature_importances_.sum())
```

:::
:::{tab-item} Explanation
The following is how to interpret tree feature importances:

1. **Share of the work:** The importances add up to 1.0, so read each one as a fraction. An importance of 0.4 means splits on that feature removed 40% of all the error the tree removed.

2. **No direction:** Importances are always 0 or more, because a split never makes the error worse. An importance tells you *how much* the tree used a feature, not whether a larger value raises or lowers the prediction. Use a coefficient, a plot, or `plot_tree` to see the direction.

3. **Units don't matter:** A split only asks which side of a threshold a value falls on. `Hours_Slept <= 8` and `Minutes_Slept <= 480` split the same rows into the same groups, so changing units doesn't change the importance.

4. **Curves and thresholds:** A tree can split on the same feature more than once, so it can capture curved relationships (for example, "too little *and* too much are both bad") that a single straight-line coefficient misses.

5. **Zero means unused, not useless:** A feature the tree never splits on gets 0. That can happen when another feature carries similar information, or when `max_depth` is small and the tree runs out of questions before reaching it.

**Cautions:** These importances are calculated from the **training data**, so an overfit tree (no `max_depth`) can give importance to features it only used to memorize noise. Features with many distinct values (like an ID number) have more possible split points and can look more important than they are. Permutation importance on a testing set (below) is a good way to double-check.

:::
:::{tab-item} Compare to Coefficients
A linear model and a tree can disagree about the same data, and both can be "right":

| The linear model says... | The tree says... | What's going on |
|---|---|---|
| Large **negative** coefficient | Positive importance | Not a disagreement. The coefficient gives the direction; the importance only measures how much the feature was used. |
| Tiny coefficient | Large importance | The feature may use small units, **or** its relationship is curved, so no single slope fits it. Plot the feature against the label to find out. |
| Large coefficient | Zero importance | The tree may have run out of depth, or another feature it split on carries the same information. |
:::
::::

## Permutation Importance
This is a technique used to measure the importance of features in a model by evaluating how much the model's performance drops when the values of a specific feature are randomly shuffled. The idea is that important features contribute significantly to the model's prediction, so shuffling their values would lead to drop in performance.

Permutation importance works with **any** model, and because it's measured on the testing set, it shows what the model relies on when predicting new data.
::::{tab-set}
:::{tab-item} Goal
1. Train a model and record its performance on the original set
2. Randomly shuffle the values of a single feature in the set
3. Calculate the performance again using the shuffled data
4. Compare the drop in performance to the original performance. **A larger drop indicates that the shuffled feature is important.**

:::
:::{tab-item} Code
```python
# Split the data into training and testing sets
train_f, test_f, train_l, test_l = train_test_split(features, labels, test_size=0.2)

# Create and train a Random Forest classifier
# n_estimators=100 builds 100 decision trees and combines their votes
# random_state=42 gives the same results every time the program is run
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(train_f, train_l)

# Evaluate the model's performance on the original testing set
original_accuracy = accuracy_score(test_l, model.predict(test_f))
print(f"Original Accuracy: {original_accuracy:.4f}")

# Calculate permutation importance: shuffle each feature 30 times and average the drop
perm_importance = permutation_importance(model, test_f, test_l, n_repeats=30, random_state=42)

# Print feature importance scores
# importances_mean is the average drop in score for each feature
print("Permutation Importance Scores:")
for f, score in zip(features.columns, perm_importance.importances_mean):
    print(f"{f}: {score:.4f}")
```

:::
::::
Remember that the larger the drop in performance after shuffling a feature, the more important that feature is. Permutation importance provides insights into the relative importance of features based on their impact on model performance.

Permutation importance describes what **this model** relies on, not what is true about the world. If a model can't use a feature well (for example, a linear model and a curved relationship), shuffling that feature won't hurt it, and the feature will look unimportant.

:::{note} Practice
Try these ideas in the [Feature Importance classwork](../classwork/ml-feature-importance.ipynb).
:::
