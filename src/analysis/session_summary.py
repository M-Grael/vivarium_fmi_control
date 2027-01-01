from src.utils.array_measures import _mean_arrays

def tidy_dataframe(df):
    events_df = df.copy()
    events_df = _mean_arrays(events_df)
    columns_to_drop = ['array', 'indice', 'valor_s', 'tempo_s']
    session_df = events_df.drop(columns=columns_to_drop, errors='ignore')
    session_df = session_df.drop_duplicates()

    return session_df, events_df
