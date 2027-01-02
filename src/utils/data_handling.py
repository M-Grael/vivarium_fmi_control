import pandas as pd

def _filter_requirement(df, requirement=6):
    df['fmi_requirement'] = df['fmi_requirement'].astype('int64')
    df = df[df['fmi_requirement'] == requirement].copy()
    return df

def percentile(n):
    def percentile_(x):
        return x.quantile(n)
    percentile_.__name__ = 'percentile_{:02.0f}'.format(n*100)
    return percentile_


def _descriptive_measures_arrays(df):
    arrays_group_df = df.groupby(['sid', 'array'])['valor_s'].agg(
        mean='mean',
        sem='sem',
        median='median',
        q25=lambda x: x.quantile(0.25),
        q75=lambda x: x.quantile(0.75),
    ).reset_index()

    arrays_pivot = arrays_group_df.pivot(
        index='sid',
        columns='array',
        values=['mean', 'sem', 'median', 'q25', 'q75']
    )

    arrays_pivot.columns = [f'{col}_{metric}' for metric, col in arrays_pivot.columns]
    arrays_pivot = arrays_pivot.reset_index()

    df = pd.merge(df, arrays_pivot, on='sid')
    df = df.rename(columns={
        'IRT_Array_mean': 'irt_mean',
        'Latency_Array_mean': 'latency_mean',
        'Inter_Lever_Press_Time_mean': 'ilpt_mean',
        'IRT_Array_sem': 'irt_sem',
        'Latency_Array_sem': 'latency_sem',
        'Inter_Lever_Press_Time_sem': 'ilpt_sem',
        'IRT_Array_median': 'irt_median',
        'Latency_Array_median': 'latency_median',
        'Inter_Lever_Press_Time_median': 'ilpt_median',
        'IRT_Array_q25': 'irt_q25',
        'Latency_Array_q25': 'latency_q25',
        'Inter_Lever_Press_Time_q25': 'ilpt_q25',
        'IRT_Array_q75': 'irt_q75',
        'Latency_Array_q75': 'latency_q75',
        'Inter_Lever_Press_Time_q75': 'ilpt_q75'
    })
    return df

def tidy_dataframe(df):
    events_df = df.copy()
    events_df = _descriptive_measures_arrays(events_df)
    columns_to_drop = ['array', 'indice', 'valor_s', 'tempo_s']
    session_df = events_df.drop(columns=columns_to_drop, errors='ignore')
    session_df = session_df.drop_duplicates()

    return session_df, events_df

