import pandas as pd
from typing import Dict

stations = {
    188: 'AURN Bristol Centre',
    203: 'Brislington Depot',
    206: 'Rupert Street',
    209: 'IKEA M32',
    213: 'Old Market',
    215: 'Parson Street School',
    228: 'Temple Meads Station',
    270: 'Wells Road',
    271: 'Trailer Portway P&R',
    375: 'Newfoundland Road Police Station',
    395: "Shiner's Garage",
    452: 'AURN St Pauls',
    447: 'Bath Road',
    459: 'Cheltenham Road \ Station Road',
    463: 'Fishponds Road',
    481: 'CREATE Centre Roof',
    500: 'Temple Way',
    501: 'Colston Avenue'
}


def filter_df(df_: pd.DataFrame, stations_dict: Dict[int, str]) -> pd.DataFrame:
    na = df_.isna()['SiteID']
    na_idx = na[na].index.tolist()
    print('\nFollowing rows have missing SiteID:')
    print(na_idx)
    # when there is no value for SiteID, drop the row
    df_ = df_.dropna(subset=['SiteID'])
    df_ = df_[df_['SiteID'].isin(stations_dict.keys())]
    print('\nFollowing rows have mismatch between SiteID and Location:')
    for k, v in stations_dict.items():
        mismatch = df_.loc[((df_['SiteID'] == k) & (df_['Location'] != v))]
        if len(mismatch) > 0:
            df_ = df_.drop(mismatch.index)
            for i, row in mismatch.iterrows():
                print(f'Line Number: {i}, SiteID: {row.SiteID}, '
                      f'Location: {row.Location}')
    return df_


df = pd.read_csv('a.csv', sep=';')

df_filter = filter_df(df, stations)

df_filter.to_csv('b.csv', sep=';', index=False)

# df_hadoop = pd.read_csv('../hadoop/b.csv', sep=';')
