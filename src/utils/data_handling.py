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


def _mean_arrays(df):
    arrays_group_df = df.groupby(['sid', 'array'])['valor_s'].agg(
        mean='mean', sem='sem', median='median', q25=percentile(0.25),
        q75=percentile(0.75),
    ).reset_index()

    arrays_mean = arrays_group_df.pivot_table(columns='array', index='sid', values='mean')
    arrays_sem = arrays_group_df.pivot_table(columns='array', index='sid', values='sem')
    arrays_median = arrays_group_df.pivot_table(columns='array', index='sid', values='median')
    arrays_q25 = arrays_group_df.pivot_table(columns='array', index='sid', values='q25')
    arrays_q75 = arrays_group_df.pivot_table(columns='array', index='sid', values='q75')

    arrays_sem = arrays_sem.rename(columns=lambda column: f'{column}_sem')
    arrays_median = arrays_median.rename(columns=lambda column: f'{column}_median')
    arrays_q25 = arrays_q25.rename(columns=lambda column: f'{column}_q25')
    arrays_q75 = arrays_q75.rename(columns=lambda column: f'{column}_q75')

    arrays_pivot = pd.merge(arrays_mean, arrays_sem, on='sid')
    arrays_pivot = pd.merge(arrays_pivot, arrays_median, on='sid')
    arrays_pivot = pd.merge(arrays_pivot, arrays_q25, on='sid')
    arrays_pivot = pd.merge(arrays_pivot, arrays_q75, on='sid')


    df = pd.merge(df, arrays_pivot, on='sid')
    df = df.rename(columns={
        'IRT_Array': 'irt_mean',
        'Latency_Array': 'latency_mean',
        'IRT_Array_sem': 'irt_sem',
        'Latency_Array_sem': 'latency_sem',
        'IRT_Array_median': 'irt_median',
        'Latency_Array_median': 'latency_median',
        'IRT_Array_q25': 'irt_q25',
        'Latency_Array_q25': 'latency_q25',
        'IRT_Array_q75': 'irt_q75',
        'Latency_Array_q75': 'latency_q75',
    })
    return df

def tidy_dataframe(df):
    events_df = df.copy()
    events_df = _mean_arrays(events_df)
    columns_to_drop = ['array', 'indice', 'valor_s', 'tempo_s']
    session_df = events_df.drop(columns=columns_to_drop, errors='ignore')
    session_df = session_df.drop_duplicates()

    return session_df, events_df

