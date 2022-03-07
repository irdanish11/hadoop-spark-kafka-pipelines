import pandas as pd
import numpy as np
from tqdm import tqdm
from matplotlib import pyplot as plt


def grouped_bar_plot(g1, g2, labels, title, xlabel, ylabel, filename, legend):
    x = np.arange(len(labels))  # the label locations
    width = 0.35  # the width of the bars

    fig, ax = plt.subplots()
    rects1 = ax.bar(x - width / 2, g1, width, label=legend[0])
    rects2 = ax.bar(x + width / 2, g2, width, label=legend[1])

    # Add some text for labels, title and custom x-axis tick labels, etc.
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45)
    ax.legend()

    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate('{}'.format(height),
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom')

    autolabel(rects1)
    # autolabel(rects2)
    fig.tight_layout()
    plt.savefig(filename)
    plt.show()


def vis_1(df: pd.DataFrame):
    print('Visualizing 1')
    df = df.loc[(df['Date Time'] > '2000-01-01') &
                (df['Date Time'] < '2012-12-31')]
    df.dropna(subset=['SO2', 'CO'], inplace=True)
    years = np.arange(2000, 2013)
    so2, co = [], []
    for year in tqdm(years):
        df_year = df[df['Date Time'].str.contains(str(year))]
        so2.append(float('{0:.2f}'.format(df_year['SO2'].mean())))
        co.append(float('{0:.2f}'.format(df_year['CO'].mean())))
    labels = [str(year)[2:] for year in years]
    grouped_bar_plot(so2, co, labels, 'Average SO2 and CO in each year', 'Year',
                     'Average Concentration (μg/m3)', 'Figure1.svg',
                     ['SO2', 'CO'])
                     
                     
if __name__ == '__main__':
    csv_path = '../data/bristol-air-quality-data-sep-comma.csv'
    print('Reading data')
    df = pd.read_csv(csv_path)
    vis_1(df)
    
    
                         
