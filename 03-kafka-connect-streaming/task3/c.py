from plotly.graph_objects import Figure
import plotly.figure_factory as ff
import plotly.graph_objects as go
from collections import Counter
import numpy as np


def closeness_figure(closeness_score: np.ndarray) -> Figure:
    fig_closeness = ff.create_distplot([list(closeness_score)],
                                       ['Closeness Centrality Distribution'],
                                       bin_size=.01,
                                       histnorm='probability')
    fig_closeness.update_layout(title='Closeness Centrality Distribution',
                                xaxis_title='Probability',
                                yaxis_title='Closeness Centrality Value',
                                width=1200)
    return fig_closeness


def clustering_figure(clustering_labels) -> Figure:
    counter_clus = Counter(clustering_labels)
    counter_clus = dict(sorted(counter_clus.items(), key=lambda item: item[0]))
    x_clus, y_clus = [], []
    for k, v in counter_clus.items():
        x_clus.append(k)
        y_clus.append(v)
    fig_clustering = go.Figure(data=[go.Bar(x=x_clus, y=y_clus, text=y_clus,
                                            textposition='auto')])
    fig_clustering.update_layout(title='Louvain Clustering Labels for Nodes',
                                 xaxis_title='Label Number',
                                 yaxis_title='Node(Users) Count', width=1000)
    return fig_clustering


def weisfeiler_lehman_fig(topology) -> Figure:
    counter_wl = Counter(topology["wl_labels"])
    counter_wl = dict(sorted(counter_wl.items(), key=lambda item: item[0]))
    x_wl, y_wl = [], []
    for k, v in counter_wl.items():
        x_wl.append(k)
        y_wl.append(v)
    fig_we_le = go.Figure(data=[go.Bar(x=x_wl, y=y_wl, text=y_wl,
                                       textposition='auto')])
    fig_we_le.update_layout(title='Weisfeiler Lehman Labels for Nodes',
                            xaxis_title='Label Number',
                            yaxis_title='Node(Users) Count', width=1000)
    return fig_we_le
