import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
import os

OUTPUT_LOCAL = Path(os.environ.get('OUTPUT_LOCAL'))
OUTPUT_DRIVE = Path(os.environ.get('OUTPUT_DRIVE'))
OUTPUTS_PATHS = [OUTPUT_LOCAL, OUTPUT_DRIVE]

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

def tidy_dataframe(df, exportar_excel):
    events_df = df.copy()
    events_df = _mean_arrays(events_df)
    columns_to_drop = ['array', 'indice', 'valor_s', 'tempo_s']
    session_df = events_df.drop(columns=columns_to_drop, errors='ignore')
    session_df = session_df.drop_duplicates()

    if exportar_excel:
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

    return session_df, events_df

def last_five_sessions_ind(df, distribution_values=True):
    measures = (
        ['irt_median', 'latency_median', 'efficiency']
        if distribution_values
        else ['irt_mean', 'latency_mean', 'efficiency']
    )

    iqr = ['irt_q25', 'irt_q75', 'latency_q25', 'latency_q75']

    for subject in df['subject'].unique():
        df_ind = (
            df[df['subject'] == subject]
            .sort_values('session')
            .tail(5)
            .reset_index(drop=True)
        )
        df_ind['session_i'] = df_ind.index + 1
        df_ind['efficiency'] = df_ind['correct_trials'] / df_ind['trials']
        last_session_i = df_ind['session_i'].max()

        fig, axes = plt.subplots(3, 1, figsize=(6, 6))
        axes = axes.flatten()
        for i, ax in enumerate(axes):
            for requirement in df_ind['fmi_requirement'].unique():
                df_plot = df_ind[df_ind['fmi_requirement'] == requirement].copy()
                if i in (0, 1) and not distribution_values:
                    sem_column = 'irt_sem' if i == 0 else 'latency_sem'
                    ax.errorbar(df_plot['session_i'], df_plot[measures[i]],
                                yerr=df_plot[sem_column], fmt='s-',
                                ecolor='black', color='black', capsize=3)
                elif i in (0, 1) and distribution_values:
                    iqr_plot = iqr[:2] if i == 0 else iqr[2:]
                    pad = 0.2
                    x = df_plot['session_i'].to_numpy()
                    y_low = df_plot[iqr_plot[0]].to_numpy()
                    y_high = df_plot[iqr_plot[1]].to_numpy()

                    x_fill = [x[0] - pad, *x, x[-1] + pad]
                    y_low_fill = [y_low[0], *y_low, y_low[-1]]
                    y_high_fill = [y_high[0], *y_high, y_high[-1]]

                    ax.fill_between(x_fill, y_low_fill, y_high_fill, alpha=0.2, color='gray')
                    ax.plot(df_plot['session_i'], df_plot[measures[i]], color='black', marker='s')
                else:
                    ax.plot(df_plot['session_i'], df_plot[measures[i]], color='black', marker='s')

                for x, y in zip(df_plot['session_i'], df_plot[measures[i]]):
                    ax.annotate(f'{y:.2f}', xy=(x, y), xytext=(0, -6),
                                textcoords='offset points', ha='center',
                                va='top', fontsize=8)

                if i == 0: 
                    ax.text(df_plot['session_i'].mean(), 1, str(requirement),
                            transform=ax.get_xaxis_transform(), va='center', ha='center')

                session_max = df_plot['session_i'].max()
                if session_max < last_session_i:
                    ax.axvline(session_max + 0.5, ls='--', color='black')

            if i == 2:
                ax.set_ylim(0, 1)
            elif i == 1:
                ax.set_ylim(0, 2)
            else:
                ax.set_ylim(0, 6)

            ax.set_xlim(0.5, 5.5)
            ax.set_xticks(range(1, 6))
            

            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.set_ylabel(measures[i])

        fig.suptitle(f'rat nº {subject}')
        fig.supxlabel('Last five sessions')
        fig.tight_layout()

        for OUTPUT_PATH in OUTPUTS_PATHS:
            OUTPUT_PATH = OUTPUT_PATH / 'preliminary_data' / 'last_five_sessions_individual_performance'
            OUTPUT_PATH.mkdir(parents=True, exist_ok=True) 
            fig.savefig(OUTPUT_PATH / f'{subject}.png', dpi=400)

        plt.close(fig)

def temporal_regulation_draft(irts, T):
    import pymc as pm
    import arviz as az

    with pm.Model() as model:
        # Priors interpretáveis (média centrada em T e desvio padrão positivo)
        mu = pm.TruncatedNormal("mu", mu=T, sigma=T * 0.5, lower=0.0)
        sigma = pm.HalfNormal("sigma", sigma=3.0)
        
        # Verossimilhança (Gamma é sempre > 0, ideal para IRTs)
        x_ms = pm.Gamma("x_ms", mu=mu, sigma=sigma, observed=irts)
        
        # Amostragem
        idata = pm.sample(draws=1000, tune=1000, chains=2, random_seed=42)

    # 1. Imprime o sumário no terminal
    summary = az.summary(idata, var_names=["mu", "sigma"])
    print("\n--- Sumário da Posterior ---")
    print(summary)

    # 2. Plota e exibe a janela do gráfico
    az.plot_posterior(idata, var_names=["mu", "sigma"], ref_val={"mu": [{"ref_val": T}]})
    plt.tight_layout()
    plt.show()

    return model, idata
    
def cumulative_rewards(df):
    df = df[['sid', 'subject', 'session', 'fmi_requirement',
             'array', 'indice', 'valor_s', 'tempo_s']].copy()
    df_irt = df[df['array'] == 'IRT_Array'].copy()

    df_irt = df_irt.sort_values(['sid', 'subject', 'session', 'indice']).reset_index(drop=True)
    df_irt['correct'] = np.where(df_irt['valor_s'] > df_irt['fmi_requirement'], 1, 0)
    df_irt['cumulative_reward'] = df_irt.groupby('sid')['correct'].cumsum()
    df_irt['cumulative_trials'] = df_irt.groupby('sid')['correct'].cumcount() + 1
    df_irt['cumulative_eficiency'] = df_irt['cumulative_reward'] / df_irt['cumulative_trials']

    # filtro
    df_irt = df_irt[['sid', 'subject', 'session', 'fmi_requirement', 'valor_s', 'tempo_s',
                     'cumulative_reward', 'cumulative_trials', 'cumulative_eficiency']].copy()

    for subject in df_irt['subject'].unique():
        for OUTPUT_PATH in OUTPUTS_PATHS:
            subject_dir = OUTPUT_PATH / 'preliminary_data' / 'cumulative_frequency' / f'{subject}_subject'
            subject_dir.mkdir(parents=True, exist_ok=True)
            df_subject = df_irt[df_irt['subject'] == subject]

            for session in df_subject['session'].unique():
                fig_path = subject_dir / f'subj_{subject}_session_{session}.png'
                if fig_path.exists():
                    continue

                df_plot = df_subject[df_subject['session'] == session].copy()
                fig, axes = plt.subplots(1, 2, figsize=(6, 4), width_ratios=[4, 1])

                ax = axes[0]
                ax.plot(df_plot['tempo_s'], df_plot['cumulative_reward'],
                        color='black', linewidth=2, label='rewards')

                ax.plot(df_plot['tempo_s'], df_plot['cumulative_trials'],
                        color='gray', linewidth=1, ls='-', label='trials')

                ax_efficiency = ax.twinx()
                ax_efficiency.plot(df_plot['tempo_s'], df_plot['cumulative_eficiency'],
                                color='gray', linewidth=1, ls='--', label='efficiency')
                
                ax_efficiency.set_ylim(0, 1)

                last_x = df_plot['tempo_s'].iloc[-1]
                last_y = df_plot['cumulative_eficiency'].iloc[-1]

                # Anotação logo acima da linha
                ax_efficiency.annotate(
                    f'{last_y:.2f}',   
                    xy=(last_x, last_y),
                    xytext=(0, 6),         
                    textcoords='offset points',
                    ha='right',            
                    va='bottom',
                    color='gray',
                    fontsize=9
                )
                ax.set_ylim(0, 300)
                
                ax.set_xlim(0, 3600)
                ax.set_xticks([0, 3600])
                ax.set_xticklabels(['0', '60'])
                ax.set_xlabel('Time (min)')
                ax.set_ylabel('Cumulative Frequency')

                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax_efficiency.spines['top'].set_visible(False)
                ax_efficiency.spines['right'].set_visible(False)
                ax_efficiency.set_yticks([])

                fmi_requirement = df_plot['fmi_requirement'].values[0]
                ax.text(1, 0, f'FMI {fmi_requirement}s', transform=ax.transAxes, va='bottom', ha='right')
            
                fig.legend(
                    loc='lower center',
                    ncols=3,
                    frameon=False,
                    bbox_to_anchor=(0.5, 0.01)
                )

                ax = axes[1]
                
                ax.boxplot(
                    df_plot['valor_s'],
                    boxprops={'color': 'black'},
                    medianprops={'color': 'black'},
                    whiskerprops={'color': 'black'},
                    capprops={'color': 'black'},
                    flierprops={'markeredgecolor': 'black'},
                )

                median_value = df_plot['valor_s'].median()
                ax.annotate(
                    f'{median_value:.2f}',   
                    xy=(1, median_value),
                    xytext=(6, 0),         
                    textcoords='offset points',
                    ha='left',            
                    va='center',
                    color='black',
                    fontsize=9
                )

                max_irt = df_plot['valor_s'].max()
                if max_irt <= 10: ax.set_ylim(0, 10)
                else: ax.set_ylim(0, max_irt + 0.5)
                
                ax.set_ylabel('IRT distribution (s)')
                ax.set_xticks([])
                ax.set_xticklabels([])


                for spine in ['top', 'right', 'bottom']:
                    ax.spines[spine].set_visible(False)


                fig.suptitle(f'rat nº {subject} - session {session}')
                fig.tight_layout(rect=[0, 0.06, 1, 0.95])
                fig.savefig(fig_path)
                plt.close(fig)
    
if __name__ == '__main__':
    from src.io.leitura_abet import ler_abet_folder
    import os

    folder_path = Path(os.environ.get('INPUT'))
    print('Lendo folder do Dropbox...')
    print()

    dfs = ler_abet_folder(folder_path)
    print('Leitura completa. Ajeitando Dataframe')
    print()

    df_tidy = tidy_dataframe(dfs['arrays'])
    print(df_tidy.columns.values)

    df = _mean_arrays(dfs['arrays'])
    df_session = df[['sid', 'subject', 'session', 'fmi_requirement', 'trials',
                     'correct_trials', 'irt_mean', 'latency_mean',
                     'irt_sem', 'latency_sem', 'irt_median', 'latency_median',
                     'irt_q25', 'irt_q75', 'latency_q25', 'latency_q75',]].drop_duplicates()

    print('Criando graficos de performances individuais para as últimas 5 sessões')
    print()
    last_five_sessions_ind(df_session, distribution_values=True)

    print('Criando graficos individuais de frequência acumalada')
    print()
    cumulative_rewards(df)

    print('Rotina Concluída!')


    # gamma_df = df[df['fmi_requirement'] == 2]
    # filter_df = gamma_df[['sid', 'array', 'valor_s']]
    # filter_df = gamma_df[(gamma_df['sid'] == 53) & (gamma_df['array'] == 'IRT_Array')]
    # temporal_regulation_draft(filter_df['valor_s'].to_list(), 2)
