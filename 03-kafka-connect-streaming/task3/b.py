from plotly.graph_objects import Figure
import plotly.express as px
from typing import Tuple
import pandas as pd
import numpy as np


def age_completion_fig(df_prof: pd.DataFrame) -> Tuple[Figure, Figure]:
    df_profiles2 = df_prof.copy()
    df_profiles2['count'] = list(np.ones(len(df_prof), dtype=np.int32))
    fig_age = px.histogram(df_profiles2, x="age", y="count",
                           hover_data=['gender'], color='gender',
                           barmode='group', height=400)
    fig_age.update_layout(title='Gender Wise Age Count', xaxis_title='Age',
                          yaxis_title='Number of Users', width=1000)

    fig_completion = px.histogram(df_profiles2, x="completion_percentage",
                                  y="count", hover_data=['gender'],
                                  color='gender', barmode='group', height=400)
    fig_completion.update_layout(
        title='Gender Wise Profile Completion Percentage Count',
        xaxis_title='Percentage', yaxis_title='Number of Users', width=1000)
    return fig_age, fig_completion
