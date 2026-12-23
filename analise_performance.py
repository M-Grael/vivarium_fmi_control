import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def last_five_sessions_ind(df):
    OUTPUT_PATH = Path(r'results\individual_performance')
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    for subject in df['subject'].unique():
        df_ind = df[df['subject'] == subject].reset_index(drop=True).tail(5)
        df_ind['session_i'] = df_ind.index + 1
        df_ind['efficiency'] = df_ind['correct_trials'] / df_ind['trials']
        measures = ['trials', 'correct_trials', 'efficiency']

        fig, axes = plt.subplots(3, 1, figsize=(6, 6))
        axes = axes.flatten()
        for i, ax in enumerate(axes):
            for requirement in df_ind['fmi_requirement'].unique():
                df_plot = df_ind[df_ind['fmi_requirement'] ==  requirement].copy()
                ax.plot(df_plot['session_i'], df_plot[measures[i]], c='black')
                ax.scatter(df_plot['session_i'], df_plot[measures[i]], c = 'black', marker='s')
                ax.text(df_plot['session_i'].mean(), 1, str(requirement), transform=ax.get_xaxis_transform(), va='center', ha='center')
                for x, y in zip(df_plot['session_i'], df_plot[measures[i]]):
                    label = f'{y:.2f}' if measures[i] == 'efficiency' else f'{int(y)}'
                    ax.annotate(label, xy=(x, y), xytext=(0, -6), textcoords='offset points',
                                ha='center', va='top', fontsize=8)

                session_max = df_plot['session_i'].max()
                if session_max < 5:
                    ax.axvline(session_max + 0.5, ls='--', color='black')


            if i == 2:
                ax.axhline(0.9, ls='--', color='gray')
                if df_ind['efficiency'].min() > 0.8:
                    ax.set_ylim(0.8, 1)
                else:
                    ax.set_ylim(0, 1)
            else:
                ax.set_ylim(0, 350)

            ax.set_xlim(0.5, 5.5)
            if i == 0:
                ax.text(1, 1, f'rat nº {subject}', transform=ax.transAxes, ha='right', va='top')

            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            ax.set_ylabel(measures[i])


        fig.supxlabel('Last five sessions')
        fig.tight_layout()
        file_name = OUTPUT_PATH / Path(f'{subject}.png')
        fig.savefig(file_name)
        plt.close(fig)

     


if __name__ == '__main__':
    from leitura_abet import ler_abet_folder
    from pathlib import Path
    folder_path = Path(r"C:\Users\mggra\Dropbox")
    dfs = ler_abet_folder(folder_path)
    df = dfs['arrays']
    df_session = df[['sid', 'subject', 'session', 'fmi_requirement', 'trials', 'correct_trials']].drop_duplicates()

    last_five_sessions_ind(df_session)
