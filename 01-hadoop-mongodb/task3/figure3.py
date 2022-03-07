import pandas as pd
import numpy as np
from tqdm import tqdm
from matplotlib import pyplot as plt


def vis_3(df: pd.DataFrame):
    print('Visualizing 3')
    df = df.dropna(subset=['Location'])
    locations = df['Location'].unique()
    not_working = df[df['Current'] == False]['Location'].unique()
    labels = 'Operating', 'Not Operating'
    sizes = [len(locations) - len(not_working), len(not_working)]

    fig1, ax1 = plt.subplots()
    ax1.pie(sizes, labels=labels, autopct='%1.1f%%',
            shadow=True, startangle=90)
    ax1.axis('equal')
    plt.title('Percentage of Monitors that are Operating vs Not Operating')
    plt.savefig('Figure3.svg')
    plt.show()
                     
                     
if __name__ == '__main__':
    csv_path = '../data/bristol-air-quality-data-sep-comma.csv'
    print('Reading data')
    df = pd.read_csv(csv_path)
    vis_3(df)
    
    
                         
