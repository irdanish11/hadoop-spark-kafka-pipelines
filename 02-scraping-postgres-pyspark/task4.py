from __future__ import annotations
from typing import List, Dict
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd
import os


def grouped_barplot(prices: Dict[str, List[int]], name: str) -> None:
    data = {'prices': [], 'label': [], 'group': []}
    for key, value in prices.items():
        data['prices'].extend(value)
        data['label'].extend([key]*len(value))
        data['group'].extend([1, 2, 3])
    df = pd.DataFrame(data)
    sns.set(style="whitegrid")
    g = sns.catplot(x="label", y="prices", data=df, kind="bar", hue='group',
                    ci="sd", palette="dark", alpha=.6, height=6)
    g.despine(left=True)
    g.set_axis_labels("Period", "Average Price Per Canal")
    plt.title('Area Index/Group wise Average Price Per Canal')
    # g.legend.set_title("Area Groups")
    # plt.legend(loc='upper right')
    os.makedirs('plots', exist_ok=True)
    plt.savefig(os.path.join('plots', f'{name}.svg'), dpi=500)
    plt.show()


def plot_dist(data: List[float | int], title: str, xlabel: str, ylabel: str,
              name: str) -> None:
    ax = sns.distplot(data)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    os.makedirs('plots', exist_ok=True)
    plt.savefig(os.path.join('plots', name + '- dist' + ".svg"), dpi=500)
    plt.show()
    plt.clf()
    ax = sns.histplot(data)
    plt.title(title + ' Histogram')
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    os.makedirs('plots', exist_ok=True)
    plt.savefig(os.path.join('plots', name + '- hist' + ".svg"), dpi=500)
    plt.show()

