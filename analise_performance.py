import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import pymc as pm
import arviz as az

def mean_arrays(df):
    arrays_group_df = df.groupby(['sid', 'array'])['valor_s'].agg(
        mean='mean', sem='sem', median='median'
    ).reset_index()

    arrays_mean = arrays_group_df.pivot_table(columns='array', index='sid', values='mean')
    arrays_sem = arrays_group_df.pivot_table(columns='array', index='sid', values='sem')
    arrays_median = arrays_group_df.pivot_table(columns='array', index='sid', values='median')

    arrays_sem = arrays_sem.rename(columns=lambda column: f'{column}_sem')
    arrays_median = arrays_median.rename(columns=lambda column: f'{column}_median')

    arrays_pivot = pd.merge(arrays_mean, arrays_sem, on='sid')
    arrays_pivot = pd.merge(arrays_pivot, arrays_median, on='sid')

    df = pd.merge(df, arrays_pivot, on='sid')
    df = df.rename(columns={
        'IRT_Array': 'irt_mean',
        'Latency_Array': 'latency_mean',
        'IRT_Array_sem': 'irt_sem',
        'Latency_Array_sem': 'latency_sem',
        'IRT_Array_median': 'irt_median',
        'Latency_Array_median': 'latency_median',
    })
    return df

def last_five_sessions_ind(df, distribution_values=True):
    OUTPUT_PATH = Path('results') / 'individual_performance'
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    measures = (
        ['irt_median', 'latency_median', 'efficiency']
        if distribution_values
        else ['irt_mean', 'latency_mean', 'efficiency']
    )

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
                if not distribution_values and i in (0, 1):
                    sem_column = 'irt_sem' if i == 0 else 'latency_sem'
                    ax.errorbar(df_plot['session_i'], df_plot[measures[i]],
                                yerr=df_plot[sem_column], fmt='s-',
                                ecolor='black', color='black', capsize=3)
                else:
                    ax.plot(df_plot['session_i'], df_plot[measures[i]], color='black', marker='s')

                for x, y in zip(df_plot['session_i'], df_plot[measures[i]]):
                    ax.annotate(f'{y:.2f}', xy=(x, y), xytext=(0, -6),
                                textcoords='offset points', ha='center',
                                va='top', fontsize=8)

                ax.text(df_plot['session_i'].mean(), 1, str(requirement),
                        transform=ax.get_xaxis_transform(), va='center', ha='center')

                session_max = df_plot['session_i'].max()
                if session_max < last_session_i:
                    ax.axvline(session_max + 0.5, ls='--', color='black')

            if i == 2:
                ax.axhline(0.9, ls='--', color='gray')
                ax.set_ylim(0.8, 1) if df_ind['efficiency'].min() > 0.8 else ax.set_ylim(0, 1)
            else:
                ax.set_ylim(0, 6)

            ax.set_xlim(0.5, 5.5)
            ax.set_xticks(range(1, 6))
            if i == 0:
                ax.text(1, 1, f'rat nº {subject}', transform=ax.transAxes, ha='right', va='top')

            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.set_ylabel(measures[i])

        fig.supxlabel('Last five sessions')
        fig.tight_layout()
        fig.savefig(OUTPUT_PATH / f'{subject}.png')
        plt.close(fig)


def temporal_regulation_draft(irts, T):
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
    

if __name__ == '__main__':
    from leitura_abet import ler_abet_folder
    folder_path = Path(r"C:\Users\mggra\Dropbox")
    dfs = ler_abet_folder(folder_path)
    df = mean_arrays(dfs['arrays'])
    df_session = df[['sid', 'subject', 'session', 'fmi_requirement', 'trials',
                     'correct_trials', 'irt_mean', 'latency_mean',
                     'irt_sem', 'latency_sem', 'irt_median', 'latency_median']].drop_duplicates()

    last_five_sessions_ind(df_session, distribution_values=True)

    gamma_df = df[df['fmi_requirement'] == 2]
    filter_df = gamma_df[['sid', 'array', 'valor_s']]
    filter_df = gamma_df[(gamma_df['sid'] == 53) & (gamma_df['array'] == 'IRT_Array')]
    # temporal_regulation_draft(filter_df['valor_s'].to_list(), 2)