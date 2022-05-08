from __future__ import annotations
from pyspark.sql import SparkSession, DataFrame
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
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


def query_db(sql: str, spark: SparkSession, host: str = 'localhost',
             dbname: str = 'assignment2') -> DataFrame:
    user = "postgres"
    port = "5432"
    file = 'temp.csv'
    # connecting to db
    conn = psycopg2.connect(host=host, database=dbname, user=user, port=port)
    cur = conn.cursor()
    print('\n\nReading the DB!')
    SQL_for_file_output = "COPY ({0}) TO STDOUT WITH CSV HEADER".format(sql)
    with open(file, 'w') as this_file:
        cur.copy_expert(SQL_for_file_output, this_file)
    cur.close()
    conn.close()
    df_query = spark.read.csv(file, header=True)
    # os.remove(file)
    return df_query


def log_pp(properties: List[Tuple[str, str, str, float]]) -> None:
    print('{}{}{}{}'.format('property_id'.ljust(20), 'ratio'.ljust(15),
                            'price'.ljust(15), 'twelve_month'.ljust(15)))
    for (prop_id, price, tm, ratio) in properties:
        r = '{0:.6f}'.format(ratio)
        print('{}{}{}{}'.format(str(prop_id).ljust(20), r.ljust(15),
                                price.ljust(15), tm))


def yearly_price_ratio(spark: SparkSession, query: str) -> List[float]:
    df = query_db(query, spark)
    rdd = df.rdd.map(lambda x: (x[0], x[1], x[2], int(x[1]) / int(x[2])))
    rdd2 = rdd.sortBy(lambda x: x[3])
    rdd3 = rdd.map(lambda x: x[3])
    least_five = rdd2.take(5)
    max_five = rdd2.top(5, lambda x: x[3])
    print(f'Average price ratio: {rdd3.mean():.6f}')
    print('\n1. The top 5 properties that gained the most '
          'in price in a year are:')
    log_pp(max_five)
    print('\n2. The top 5 properties that lost the most '
          'in price in a year are:')
    log_pp(least_five)
    return rdd3.collect()


def log_ap(properties: List[Tuple[str, str, str, str, str, float]]) -> None:
    print('{}{}{}{}{}{}'.format('property_id'.ljust(20), 'ratio'.ljust(15),
                                'price'.ljust(15), 'area'.ljust(10),
                                'beds'.ljust(10), 'baths'.ljust(10)))
    for (prop_id, price, area, beds, baths, ratio) in properties:
        r = '{0:.2f}'.format(ratio)
        print('{}{}{}{}{}{}'.format(prop_id.ljust(20), r.ljust(15),
                                    price.ljust(15), area.ljust(10),
                                    baths.ljust(10), beds.ljust(10)))


def area_price_ratio(spark: SparkSession, query: str) -> List[float]:
    df = query_db(query, spark)
    rdd = df.rdd.map(lambda x: (x[0], x[1], x[2], x[3], x[4],
                                int(x[1]) / float(x[2])))
    rdd2 = rdd.sortBy(lambda x: x[5])
    rdd3 = rdd.map(lambda x: x[5])
    least_five = rdd2.take(5)
    max_five = rdd2.top(5, lambda x: x[5])

    print(f'\n\nAverage price to area ratio: {rdd3.mean():.2f}')
    price_sum = rdd.map(lambda x: int(x[1])).sum()
    area_sum = rdd.map(lambda x: float(x[2])).sum()
    print(f'Average price of 1 Canal: {price_sum / area_sum:.2f}')
    print('3. \nThe top 5 properties that gained the most '
          'in price per area are:')
    log_ap(max_five)
    print('\n4. The top 5 properties that lost the most in price per area are:')
    log_ap(least_five)
    return rdd3.collect()


def old_add_properties(spark: SparkSession, query: str
                       ) -> Tuple[List[float], List[float]]:
    df = query_db(query, spark)
    year = datetime.now() - timedelta(days=365)
    year = year.strftime('%Y-%m-%d %H:%M:%S')
    rdd = df.rdd.filter(lambda x: x[4] < year)
    rdd2 = rdd.map(lambda x: (x[0], x[1], x[2], x[3], x[4],
                              int(x[1]) / int(x[3]), int(x[1]) / float(x[2])))
    pp_ratio = rdd2.map(lambda x: x[5]).collect()
    ap_ratio = rdd2.map(lambda x: x[6]).collect()
    print('\n\n5. Houses on the market that are for sale '
          'for over 1 year & still not sold:')
    print('{}{}{}{}{}{}{}'.format('property_id'.ljust(15), 'price'.ljust(15),
                                  'area'.ljust(10), 'twelve_month'.ljust(15),
                                  'creation_date'.ljust(25),
                                  'Yearly Price Ratio'.ljust(25),
                                  'Area Price Ratio'))
    for (prop_id, price, area, tm, cd, r1, r2) in rdd2.collect():
        r1 = '{0:.5f}'.format(r1)
        r2 = '{0:.2f}'.format(r2)
        print('{}{}{}{}{}{}{}'.format(str(prop_id).ljust(15),
                                      price.ljust(15), area.ljust(10),
                                      tm.ljust(15), cd.ljust(25),
                                      r1.ljust(25), r2))
    return pp_ratio, ap_ratio


def area_based_analysis(spark: SparkSession, query: str
                        ) -> Dict[str, List[int]]:
    df = query_db(query, spark)
    rdd = df.rdd.map(lambda x: (x[0], int(x[1]) / float(x[2]),
                                int(x[3]) / float(x[2]),
                                int(x[4]) / float(x[2]),
                                int(x[5]) / float(x[2]),
                                float(x[2])))
    rdd2 = rdd.filter(lambda x: 0 < x[5] < 2)
    rdd3 = rdd.filter(lambda x: 2 <= x[5] < 3)
    rdd4 = rdd.filter(lambda x: x[5] >= 3)
    prices = {}
    cols = ['price', 'six_month', 'twelve_month', 'twentyfour_month']
    for idx, col in zip(range(1, 5), cols):
        prices_list = []
        for r in [rdd2, rdd3, rdd4]:
            prices_list.append(int(r.map(lambda x: x[idx]).mean()))
        prices[col] = prices_list
    return prices


def main():
    spark = SparkSession.builder.appName('task3').getOrCreate()
    # question 1, 2
    query = 'SELECT property_id, price, twelve_month FROM properties'
    ratio_pp = yearly_price_ratio(spark, query)
    plot_dist(ratio_pp, 'Yearly Price Ratio Distribution', 'Price Ratio',
              'Properties', '1-2. yearly_price_dist')

    # question 3, 4
    query = 'SELECT property_id, price, area, beds, baths FROM properties'
    ratio_ap = area_price_ratio(spark, query)
    plot_dist(ratio_ap, 'Area Price Ratio Distribution', 'Area Price Ratio',
              'Properties', '3-4. area_price_dist')

    # question 5
    query = """
                SELECT property_id, price, area, twelve_month, creation_date 
                FROM properties
            """
    ratio_pp, ratio_ap = old_add_properties(spark, query)
    plot_dist(ratio_pp, 'Yearly Price Ratio Dist of Properties Not Sold',
              'Price Ratio', 'Properties', '4. not_sold_yearly_price_dist')
    plot_dist(ratio_ap, 'Area Price Ratio Dist of Properties Not Sold',
              'Area Price Ratio', 'Properties',
              '4. not_sold_area_price_dist')

    # question 6
    query = """
                SELECT property_id,price, area, six_month, 
                       twelve_month, twentyfour_month 
                FROM properties
            """
    prices = area_based_analysis(spark, query)
    grouped_barplot(prices, '5-area_analysis')


if __name__ == '__main__':
    main()
