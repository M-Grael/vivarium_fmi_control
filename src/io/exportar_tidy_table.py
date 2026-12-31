import pandas as pd
from pathlib import Path
import os

OUTPUT_LOCAL = Path(os.environ.get('OUTPUT_LOCAL'))
OUTPUT_DRIVE = Path(os.environ.get('OUTPUT_DRIVE'))
OUTPUTS_PATHS = [OUTPUT_LOCAL, OUTPUT_DRIVE]

def exportar_tidy_table(session_df, events_df):
    from tqdm import tqdm
    total_etapas = len(OUTPUTS_PATHS) * 3  # 2 abas + fechamento/salvamento

    with tqdm(total=total_etapas, desc='Exportando Excel', unit='etapa',
            bar_format='{l_bar}{bar:20}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}{postfix}]') as pbar:
        for OUTPUT_PATH in OUTPUTS_PATHS:
            nome_pasta = OUTPUT_PATH.name

            with pd.ExcelWriter(OUTPUT_PATH / 'preliminary_data' / 'tidy_dataframe.xlsx') as writer:
                pbar.set_postfix_str(f'{nome_pasta} | aba: SESSION SUMMARY')
                session_df.to_excel(writer, sheet_name='SESSION SUMMARY', index=False)
                pbar.update(1)

                pbar.set_postfix_str(f'{nome_pasta} | aba: ARRAYS')
                events_df.to_excel(writer, sheet_name='ARRAYS', index=False)
                pbar.update(1)

                pbar.set_postfix_str(f'{nome_pasta} | salvando arquivo...')
            pbar.update(1)