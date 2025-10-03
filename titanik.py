import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.linear_model import LogisticRegression
import seaborn as sns

# Загрузка и подготовка данных
titanic_df = sns.load_dataset("titanic")
titanic_df = titanic_df.dropna(subset=['embarked'])

# Определение целевой переменной и признаков
y = titanic_df['survived']
X = titanic_df.drop(['survived', 'alive', 'embark_town', 'deck'], axis=1)

# Обработка категориальных переменных
X['sex'] = X['sex'].map({"male": 0, "female": 1})
X['embarked'] = X['embarked'].map({'S': 0, 'C': 1, 'Q': 2})
X['who'] = X['who'].map({"man": 0, "woman": 1, "child": 2})
X['class'] = X['class'].map({'First': 0, 'Second': 1, 'Third': 2})

# Заполнение пропущенных значений
X['age'] = X['age'].fillna(X['age'].mean())

# Разделение на обучающую и тестовую выборки
X_train, X_test, y_train, y_test = train_test_split(
    X, y, 
    shuffle=True, 
    train_size=0.85,
    random_state=42  # Добавлено для воспроизводимости
)

# Создание и обучение модели
lr = LogisticRegression(max_iter=1000)
lr.fit(X_train, y_train)

# Предсказание и оценка модели
y_predict = lr.predict(X_test)
accuracy = accuracy_score(y_test, y_predict)

print(f"Accuracy: {accuracy:.2f}")
