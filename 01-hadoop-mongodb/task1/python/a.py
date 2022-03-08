import pandas as pd

df = pd.read_csv('../../data/bristol-air-quality-data.csv', sep=';')

df_cropped = df[df['Date Time'] > '2010-01-01T00:00:00+00:00']

df_cropped.to_csv('a.csv', index=False, sep=';')

# df_hadoop = pd.read_csv('../hadoop/a.csv', sep=';')
