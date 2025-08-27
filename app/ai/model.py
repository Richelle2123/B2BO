from sklearn.linear_model import LogisticRegression
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import numpy as np

class SimpleFraudModel:
    def __init__(self):
        X, y = make_classification(
            n_samples=1500, n_features=8, n_informative=4, n_redundant=1, random_state=7
        )
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=7)
        self.clf = LogisticRegression(max_iter=500)
        self.clf.fit(X_train, y_train)
        self.auc = roc_auc_score(y_test, self.clf.predict_proba(X_test)[:,1])

    def predict_score(self, features: list[float]) -> float:
        arr = np.array(features).reshape(1, -1)
        return float(self.clf.predict_proba(arr)[:,1][0])

MODEL = SimpleFraudModel()
