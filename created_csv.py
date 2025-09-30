# разовый файл для создания csv
import pandas as pd

data = {
    'name'
    'category': ['Образование', 'Работа', 'Здоровье']
}

df = pd.DataFrame(data)
df.to_csv('category.csv', index=False)

#df = pd.read_csv('category.csv')

print(df)