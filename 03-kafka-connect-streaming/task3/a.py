from plotly.graph_objects import Figure
import plotly.express as px
from typing import Dict, Tuple
import pandas as pd


def get_pg_df(df_prof: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    pg = {
        # barchart
        'public': pd.DataFrame({
            'values': [len(df_prof[df_prof.public == 'Public']),
                       len(df_prof[df_prof.public == 'Not Public'])],
            'labels': ['Public', 'Not Public']
        }),
        'gender': pd.DataFrame({
            'values': [len(df_prof[df_prof.gender == 'Male']),
                       len(df_prof[df_prof.gender == 'Female'])],
            'labels': ['Male', 'Female']
        }),
    }
    return pg


def get_piecharts(df_prof: pd.DataFrame) -> Tuple[Figure, Figure]:
    pg = get_pg_df(df_prof)
    fig_public = px.pie(pg['public'], values='values', names='labels',
                        color='labels',
                        color_discrete_map={'Not Public': 'cyan',
                                            'Public': 'darkblue'})
    fig_public.update_layout(title='Friends privacy ratio in fetched data.',
                             width=600)
    fig_gender = px.pie(pg['gender'], values='values', names='labels',
                        color='labels',
                        color_discrete_map={'Male': '#a738a9',
                                            'Female': '#30478c'},
                        )
    fig_gender.update_layout(title='Gender ration in fetched data.', width=600)
    return fig_public, fig_gender

