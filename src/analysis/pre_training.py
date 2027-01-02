import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
import os
from src.utils.array_measures import _mean_arrays

OUTPUT_LOCAL = Path(os.environ.get('OUTPUT_LOCAL'))
OUTPUT_DRIVE = Path(os.environ.get('OUTPUT_DRIVE'))
OUTPUTS_PATHS = [OUTPUT_LOCAL, OUTPUT_DRIVE]


def tidy_dataframe(df):
    events_df = df.copy()
    events_df = _mean_arrays(events_df)
    columns_to_drop = ['array', 'indice', 'valor_s', 'tempo_s']
    session_df = events_df.drop(columns=columns_to_drop, errors='ignore')
    session_df = session_df.drop_duplicates()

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

def pre_training_progress(df):
    progress_df = df[['subject', 'session', 'fmi_requirement']].drop_duplicates()

    group_progress_mean = progress_df.groupby('session')['fmi_requirement'].mean().reset_index(name='mean')

    fig, ax = plt.subplots(1, 1, figsize=(6, 4))
    
    for i, subject in enumerate(progress_df['subject'].unique(), start=1):
        ind_progress_df = progress_df[progress_df['subject'] == subject]
        ax.plot(
            ind_progress_df['session'],
            ind_progress_df['fmi_requirement'],
            color="#D4D4D4",
            label='Individual' if i == 1 else '_nolegend_',
        )

    ax.plot(group_progress_mean['session'], group_progress_mean['mean'], color='black', linewidth=3, label='Mean')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.set_ylabel('FMI Requirement')
    ax.set_xlabel('Session')

    ax.set_xlim(left=0.5)
    ax.set_ylim((0, 6))

    x_right_lim = group_progress_mean['session'].max()
    if x_right_lim % 2 == 0:
        ax.set_xticks(range(1, x_right_lim + 1, 2))
    else: ax.set_xticks(range(1, x_right_lim, 2))
    
    fig.legend(loc='upper center', ncols=2, frameon=False)

    for OUTPUT_PATH in OUTPUTS_PATHS:
        OUTPUT_PATH = OUTPUT_PATH / 'pre_training_progress'
        OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
        plt.savefig(OUTPUT_PATH / 'PANEL_pre_training_progress.png', dpi=400)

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
    import os
    from src.io.leitura_abet import ler_abet_folder

    INPUT_FOLDER = os.environ.get('INPUT')

    raw_dfs = ler_abet_folder(INPUT_FOLDER)
    arrays_df = raw_dfs['arrays']

    pre_training_progress(df=arrays_df)