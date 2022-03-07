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


def vis_2(df: pd.DataFrame):
    print('Visualizing 2')
    df = df.dropna(subset=['Location'])
    locations = df['Location'].unique()
    # df['Temperature'] = df['Temperature'].fillna(0)
    df.dropna(subset=['NO2', 'NO'], inplace=True)
    no2, no = [], []
    for location in locations[:5]:
        df_location = df[df['Location'] == location]
        df8 = df_location[df_location['Time'] == '08:00:00+00:00']
        no2.append(float('{0:.2f}'.format(df8['NO2'].mean())))
        no.append(float('{0:.2f}'.format(df8['NO'].mean())))
    title = 'Average NO2 and NO by locations at 08:00 Hours'
    grouped_bar_plot(no, no2, locations[:5], title, 'Location',
                     'Average Concentration (μg/m3)', 'Figure2.svg',
                     ['NO', 'NO2'])
                     
                     
if __name__ == '__main__':
    csv_path = '../data/bristol-air-quality-data-sep-comma.csv'
    print('Reading data')
    df = pd.read_csv(csv_path)
    vis_2(df)
    
    
                         
