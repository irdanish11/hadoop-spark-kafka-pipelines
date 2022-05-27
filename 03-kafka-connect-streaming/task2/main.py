import os
import sknetwork as skn
import psycopg2
import pandas as pd
from tqdm import tqdm
from task2 import a, b, c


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


def main(query: str) -> None:
    df = query_db(query)
    graph = get_adjacency(df)
    # graph mining algorithm 1
    closeness_score = a.closeness_centrality(graph.adjacency)
    # graph mining algorithm 2
    clustering_labels = b.louvain_clustering(graph.adjacency)
    # graph mining algorithm 3
    topology = c.topological_analysis(graph.adjacency)


if __name__ == '__main__':
    QUERY: str = """
                    SELECT * FROM relationships
                 """
    main(QUERY)
