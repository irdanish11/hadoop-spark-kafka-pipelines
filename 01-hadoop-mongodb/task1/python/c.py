import pandas as pd
import numpy as np

df = pd.read_csv('b.csv', sep=';')

df.fillna(np.nan, inplace=True)

df.to_csv('c.csv', sep=';', index=False)
