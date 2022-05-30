from dash.dependencies import Input, Output
from plotly.graph_objects import Figure
from dash import Dash, dcc, html
from task2 import a, b, c
from typing import Tuple
import sknetwork as skn
from tqdm import tqdm
import pandas as pd
import task3 as t3
import psycopg2
import os

app = Dash(__name__)


def query_db(sql: str, host: str = 'localhost', dbname: str = 'postgres'
             ) -> pd.DataFrame:
    user = "postgres"
    port = "5432"
    file = 'temp.csv'
    # connecting to db
    print('\nConnecting to DB...')
    conn = psycopg2.connect(host=host, database=dbname, user=user, port=port)
    cur = conn.cursor()
    print('Reading the DB...')
    SQL_for_file_output = "COPY ({0}) TO STDOUT WITH CSV HEADER".format(sql)
    with open(file, 'w') as this_file:
        cur.copy_expert(SQL_for_file_output, this_file)
    cur.close()
    conn.close()
    print('Loading DataFrame...')
    df_query = pd.read_csv(file)
    print('Data read from DB...')
    os.remove(file)
    return df_query


def get_adjacency(df: pd.DataFrame) -> skn.utils.Bunch:
    edge_list = [(v1, v2) for v1, v2 in tqdm(zip(df.v1, df.v2))]
    graph = skn.data.from_edge_list(edge_list)
    return graph


def get_data(profiles_query: str, relationships_query: str
             ) -> Tuple[pd.DataFrame, pd.DataFrame, skn.utils.Bunch]:
    df_relations = query_db(relationships_query)
    graph = get_adjacency(df_relations)
    print(f'\nNumber of relationships in fetched data: {len(df_relations)}')
    names = [str(n) for n in graph.names]
    user_ids = ' (' + ','.join(names) + ')'
    sub_query = f' WHERE user_id IN {user_ids}'
    profiles_query_new = profiles_query.replace(';', sub_query)
    df_prof = query_db(profiles_query_new)
    return df_relations, df_prof, graph


def get_graph_figures(graph: skn.utils.Bunch):
    # graph mining algorithm 1
    closeness_score = a.closeness_centrality(graph.adjacency)
    fig_close = t3.c.closeness_figure(closeness_score)
    # graph mining algorithm 2
    clustering_labels = b.louvain_clustering(graph.adjacency)
    fig_clus = t3.c.clustering_figure(clustering_labels)
    # graph mining algorithm 3
    topology = c.topological_analysis(graph.adjacency)
    fig_we_le = t3.c.weisfeiler_lehman_fig(topology)
    return fig_close, fig_clus, fig_we_le


app.layout = html.Div(
    children=[
        html.H1(children="Pokec Social Media Analysis", ),
        html.P(children="Profiles Information", ),
        dcc.Graph(id='fig-public'),
        html.P(children="Gender Information", ),
        dcc.Graph(id='fig-gender'),
        html.P(children="Age Count"),
        dcc.Graph(id='fig-age'),
        html.P(children="Completion Percentage Count"),
        dcc.Graph(id='fig-completion'),
        html.P(children="Graph Mining Algorithm 1: Closeness Centrality"),
        dcc.Graph(id='fig-closeness'),
        html.P(children="Graph Mining Algorithm 2: Louvain Clustering"),
        dcc.Graph(id='fig-clustering'),
        html.P(children="Graph Mining Algorithm 3: Weisfeiler Lehman"),
        dcc.Graph(id='fig-wl'),
        dcc.Interval(
            id='interval-component',
            interval=5 * 1000,  # in milliseconds
            n_intervals=0
        )
    ]
)


@app.callback(Output('fig-public', 'figure'),
              Output('fig-gender', 'figure'),
              Output('fig-age', 'figure'),
              Output('fig-completion', 'figure'),
              Output('fig-closeness', 'figure'),
              Output('fig-clustering', 'figure'),
              Output('fig-wl', 'figure'),
              Input('interval-component', 'n_intervals'))
def draw_panel(n) -> Tuple[Figure, Figure, Figure, Figure,
                           Figure, Figure, Figure]:
    df_relations, df_prof, graph = get_data(PROFILES_QUERY,
                                            RELATIONSHIPS_QUERY)

    fig_public, fig_gender = t3.a.get_piecharts(df_prof)

    fig_age, fig_completion = t3.b.age_completion_fig(df_prof)

    fig_closeness, fig_clustering, fig_wl = get_graph_figures(graph)
    figures = (fig_public, fig_gender, fig_age, fig_completion,
               fig_closeness, fig_clustering, fig_wl)
    return figures


if __name__ == '__main__':
    PROFILES_QUERY: str = """
                            SELECT * FROM profiles;
                          """
    RELATIONSHIPS_QUERY: str = """
                                SELECT * FROM relationships
                               """
    app.run_server(debug=True)
