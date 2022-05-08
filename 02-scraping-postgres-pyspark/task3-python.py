from __future__ import annotations
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import psycopg2
import os


def grouped_barplot(prices: Dict[str, List[int]], name: str) -> None:
    data = {'prices': [], 'label': [], 'group': []}
    for key, value in prices.items():
        data['prices'].extend(value)
        data['label'].extend([key] * len(value))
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


def query_db(sql: str, host: str = 'localhost', dbname: str = 'assignment2'
             ) -> pd.DataFrame:
    user = "postgres"
    port = "5432"
    file = 'temp.csv'
    # connecting to db
    conn = psycopg2.connect(host=host, database=dbname, user=user, port=port)
    cur = conn.cursor()
    print('Reading the DB!')
    SQL_for_file_output = "COPY ({0}) TO STDOUT WITH CSV HEADER".format(sql)
    with open(file, 'w') as this_file:
        cur.copy_expert(SQL_for_file_output, this_file)
    cur.close()
    conn.close()
    df_query = pd.read_csv(file)
    os.remove(file)
    return df_query


def log_pp(properties: np.ndarray | List[int], df: pd.DataFrame,
           ratio: np.ndarray | List[float]) -> None:
    print('{}{}{}{}'.format('property_id'.ljust(20), 'ratio'.ljust(15),
                            'price'.ljust(15), 'twelve_month'.ljust(15)))
    for idx in properties:
        r = '{0:.6f}'.format(ratio[idx])
        print('{}{}{}{}'.format(str(idx).ljust(20), r.ljust(15),
                                str(df['price'][idx]).ljust(15),
                                df['twelve_month'][idx]))


def yearly_price_ratio(query: str) -> List[float] | np.ndarray:
    df = query_db(query)
    ratio = list(df['price'] / df['twelve_month'])
    # sort in ascending order
    sorted_indices = np.argsort(ratio)
    # ratio = np.sort(ratio)
    print('Average price ratio: {0:.6f}'.format(np.mean(ratio)))
    print('\n1. The top 5 properties that gained the most '
          'in price in a year are:')
    log_pp(np.flip(sorted_indices[-5:]), df, ratio)
    print('\n2. The top 5 properties that lost the most '
          'in price in a year are:')
    log_pp(sorted_indices[:5], df, ratio)
    return ratio


def log_ap(properties: np.ndarray | List[int], df: pd.DataFrame,
           ratio: np.ndarray | List[float]) -> None:
    print('{}{}{}{}{}{}'.format('property_id'.ljust(20), 'ratio'.ljust(15),
                                'price'.ljust(15), 'area'.ljust(10),
                                'beds'.ljust(10), 'baths'.ljust(10)))
    for idx in properties:
        r = '{0:.2f}'.format(ratio[idx])
        print('{}{}{}{}{}{}'.format(str(idx).ljust(20), r.ljust(15),
                                    str(df['price'][idx]).ljust(15),
                                    str(df['area'][idx]).ljust(10),
                                    str(df['baths'][idx]).ljust(10),
                                    str(df['beds'][idx]).ljust(10)))


def area_price_ratio(query: str) -> List[float] | np.ndarray:
    df = query_db(query)
    ratio = list(df['price'] / df['area'])
    # sort in ascending order
    sorted_indices = np.argsort(ratio)
    print('\n\nAverage price to area ratio: {0:.2f}'.format(np.mean(ratio)))
    avg_canal = sum(df['price']) / sum(df['area'])
    print(f'Average price of 1 Canal: {avg_canal:.2f}')
    print('3. \nThe top 5 properties that gained the most '
          'in price per area are:')
    log_ap(np.flip(sorted_indices[-5:]), df, ratio)
    print('\n4. The top 5 properties that lost the most in price per area are:')
    log_ap(sorted_indices[:5], df, ratio)
    return ratio


def old_add_properties(query: str) -> Tuple[np.ndarray | List[float],
                                            np.ndarray | List[float]]:
    df = query_db(query)
    year = datetime.now() - timedelta(days=365)
    older_prop = df[df['creation_date'] < year.strftime('%Y-%m-%d %H:%M:%S')]
    ratio_pp = list(older_prop['price'] / older_prop['twelve_month'])
    ratio_ap = list(older_prop['price'] / older_prop['area'])
    print('\n\n5. Houses on the market that are for sale '
          'for over 1 year & still not sold:')
    print('{}{}{}{}{}{}{}'.format('property_id'.ljust(15), 'price'.ljust(15),
                                  'area'.ljust(10), 'twelve_month'.ljust(15),
                                  'creation_date'.ljust(25),
                                  'Yearly Price Ratio'.ljust(25),
                                  'Area Price Ratio'))
    for (idx, row), r1, r2 in zip(older_prop.iterrows(), ratio_pp, ratio_ap):
        r1 = '{0:.5f}'.format(r1)
        r2 = '{0:.2f}'.format(r2)
        print('{}{}{}{}{}{}{}'.format(str(idx).ljust(15),
                                      str(row['price']).ljust(15),
                                      str(row['area']).ljust(10),
                                      str(row['twelve_month']).ljust(15),
                                      str(row['creation_date']).ljust(25),
                                      r1.ljust(25), r2.ljust(20)))
    return ratio_pp, ratio_ap


def area_based_analysis(query: str) -> Dict[str, List[int]]:
    df = query_db(query)
    df['price'] /= df['area']
    df['six_month'] /= df['area']
    df['twelve_month'] /= df['area']
    df['twentyfour_month'] /= df['area']

    df1 = df.loc[(df.area > 0) & (df.area < 2)]
    df2 = df.loc[(df.area >= 2) & (df.area < 3)]
    df3 = df.loc[(df.area >= 3)]

    cols = ['price', 'six_month', 'twelve_month', 'twentyfour_month']
    prices = {}
    for col in cols:
        prices_list = []
        for d in [df1, df2, df3]:
            prices_list.append(int(d[col].mean()))
        prices[col] = prices_list
    return prices


def main():
    # question 1, 2
    ratio_pp = yearly_price_ratio('SELECT price, twelve_month FROM properties')
    plot_dist(ratio_pp, 'Yearly Price Ratio Distribution', 'Price Ratio',
              'Properties', '1-2. yearly_price_dist')

    # question 3, 4
    query = 'SELECT price, area, beds, baths FROM properties'
    ratio_ap = area_price_ratio(query)
    plot_dist(ratio_ap, 'Area Price Ratio Distribution', 'Area Price Ratio',
              'Properties', '3-4. area_price_dist')

    # question 5
    query = """
                SELECT price, area, twelve_month, creation_date 
                FROM properties
            """
    ratio_pp, ratio_ap = old_add_properties(query)
    plot_dist(ratio_pp, 'Yearly Price Ratio Dist of Properties Not Sold',
              'Price Ratio', 'Properties', '4. not_sold_yearly_price_dist')
    plot_dist(ratio_ap, 'Area Price Ratio Dist of Properties Not Sold',
              'Area Price Ratio', 'Properties',
              '4. not_sold_area_price_dist')

    # question 6
    query = """
                SELECT price, area, six_month, twelve_month, twentyfour_month 
                FROM properties
            """
    prices = area_based_analysis(query)
    grouped_barplot(prices, '5-area_analysis')


if __name__ == '__main__':
    main()
