import pandas as pd

df = pd.read_csv("bangladesh_student_performance.csv")

print(df.head())
print(df.shape)
print(df.columns.tolist())