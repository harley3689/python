import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.linear_model import LogisticRegression
import seaborn as sns


titanic_df = sns.load_dataset("titanic")
titanic_df = titanic_df.dropna(subset=['embarked'])
y = titanic_df['survived']
X = titanic_df.drop(['survived', 'alive'], axis=1)
y.sum(), y.shape[0]
X
X['sex'].unique()
X['sex'] = X['sex'].map({"male": 0, "female": 1})
X
X['sex'].unique()
X.drop("embark_town", axis=1, inplace=True)
X.shape
X = X.dropna(subset=['embarked'])
X['embarked'].unique()
X['embarked'] = X['embarked'].map({'S': 0, 'C': 1, 'Q': 2})
X['embarked'].unique()
X['who'].unique()
X['who'] = X['who'].map({"man": 0, "woman": 1, "child": 2})
X['class'] = X['class'].map({'First': 0, 'Second': 1, 'Third': 2})
X.drop('deck', axis=1, inplace=True)
X['age'] = X['age'].fillna(X['age'].mean())
X_train, X_test, y_train, y_test = train_test_split(X, y, shuffle=True, train_size=0.85)
X_train.shape, X_test.shape
assert X.shape[0] == X_train.shape[0] + X_test.shape[0], 'Размеры не соответствуют'
lr = LogisticRegression(max_iter=1000)
lr.fit(X_train, y_train)
lr.get_params()
y_predict = lr.predict(X_test)
lr.predict(X_test.iloc[[3]])
accuracy_score(y_test, y_predict)