import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import math
from pathlib import Path
import os

OUTPUT_LOCAL = Path(os.environ.get('OUTPUT_LOCAL')) / 'health_control'
OUTPUT_DRIVE = Path(os.environ.get('OUTPUT_DRIVE')) / 'health_control'
OUTPUTS_PATHS = [OUTPUT_LOCAL, OUTPUT_DRIVE]

for OUTPUT_PATH in OUTPUTS_PATHS:
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

def __roundup(x):
    return int(math.ceil(x / 50)) * 50
def __rounddown(x):
    return int(math.floor(x / 50)) * 50 

def estabilidade_de_peso(df, show_plot = False):
    df = df.copy()

    df['data'] = pd.to_datetime(df['data'])
    df = df.dropna(subset='peso')
    df = (
        df.dropna(subset=['peso'])
        .sort_values(['id', 'data'])
        .reset_index(drop=True)
    )
    df = df.groupby('id').tail(7).reset_index(drop=True)
    df['session_i'] = df.groupby('id').cumcount() + 1

    media_3 = df[df['session_i'] <= 3].groupby('id')['peso'].mean()

    # map alinha pelo id, então cada linha recebe a média do seu id
    df['peso_estavel'] = df['id'].map(media_3)
    df['diff_estavel'] = df['peso'] / df['peso_estavel']

    fig, axes = plt.subplots(6, 3, figsize=(8, 8))
    axes = axes.flatten()
    for i, ax in enumerate(axes):

        df_rato = df[df['id'] == i + 1].copy()

        ax.fill_between([3.5, 7.5], 0.8, 1.2, color="#F78F8F", alpha=1)
        ax.fill_between([3.5, 7.5], 0.9, 1.1, color="#F8F7C4", alpha=1)

        if df_rato['diff_estavel'].iloc[-1] > 1.10:
            ax.set_facecolor("#FDFBC9")
        if df_rato['diff_estavel'].iloc[-1] < 0.9:
            ax.set_facecolor("#FDFBC9")
        
        ax.scatter(df_rato['session_i'], df_rato['diff_estavel'], color='black', marker='s')
        ax.plot(df_rato['session_i'][:3], df_rato['diff_estavel'][:3], color='black', linewidth=1)
        
        ax.set_ylim(0.8, 1.2)
        ax.set_xlim(0.5, 7.5)

        ax.set_xticks(range(1, 8))
        ax.set_xticklabels([])

        if i == 17:
            dias = pd.to_datetime(df_rato['data']).dt.strftime('%d')
            ax.set_xticklabels(dias)

        if i == 0:
            ax.set_yticks([0.8, 1, 1.2])
        else:
            ax.set_yticks([])

        label_text = f'nº rato = {i + 1}' if i == 0 else f'{i + 1}'
        ax.text(0.01, 0.99, label_text, transform=ax.transAxes, va='top', ha='left')
        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)

    fig.suptitle('Diferença relativa das últimas quatro pesagens em relação à estabilidade\nobservada nas três sessões anteriores')
    fig.supxlabel('Data da pesagem')

    fig.tight_layout()
    for OUTPUT_PATH in OUTPUTS_PATHS:
        plt.savefig(OUTPUT_PATH / 'diferenca_estabilidade.png', dpi=400)
    
    if show_plot:
        plt.show()
    plt.close()

def evolucao_peso(df, show_plot = False):
    df = df.copy()

    df['data'] = pd.to_datetime(df['data'])
    df = df.dropna(subset='peso')

    df = df.sort_values(by=['id', 'data']).reset_index(drop=True)
    df = df.groupby('id').tail(7).reset_index(drop=True)
    df['session_i'] = df.groupby('id').cumcount() + 1

    data_min = df['data'].min()
    data_max = df['data'].max()

    peso_max = __roundup(df['peso'].max())
    peso_min = __rounddown(df['peso'].min())

    fig, axes = plt.subplots(3, 6, figsize=(10, 5))
    axes = axes.flatten()
    for i, ax in enumerate(axes):

        df_rato = df[df['id'] == i + 1].copy()
        ax.scatter(df_rato['session_i'], df_rato['peso'], color='black', marker='s')
        ax.plot(df_rato['session_i'], df_rato['peso'], color='black', linewidth=1)


        ax.set_xlim(0.5, 7.5)
        ax.set_ylim(peso_min, peso_max)

        ax.set_yticks(range(peso_min, peso_max + 1, 25))
        ax.set_xticks([])

        if i == 0:
            ticks = ax.get_yticks()
            labels = [ticks[0]] + [''] * (len(ticks) - 2) + [ticks[-1]]
            ax.set_yticklabels(labels)
        else:
            ax.set_yticklabels([])

        label_text = f'nº = {i + 1}' if i == 0 else f'{i + 1}'
        ax.text(1.0, 1.0, label_text, transform=ax.transAxes, va='top', ha='right')


        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)

    fig.suptitle(f'Peso em gramas das últimas 7 pesagens\n\n{data_min.day}/{data_min.month}/{data_min.year} — {data_max.day}/{data_max.month}/{data_max.year}')
    fig.tight_layout()
    for OUTPUT_PATH in OUTPUTS_PATHS:
        plt.savefig(OUTPUT_PATH / 'ultimas_sete_pesagens.png', dpi=400)    

    if show_plot:
        plt.show()
    plt.close()

def peso_alvo(df, show_plot = False, exclude_last = True):
    df = df.copy()
    inicial = df[df['data']=='2026-12-02'].copy()
    peso_alvo = dict(zip(inicial['id'], round(inicial['peso'] * 0.85, 2)))
    df['alvo'] = df['id'].map(peso_alvo)

    df = df.sort_values(by=['id', 'data']).reset_index(drop=True)
    
    if exclude_last:
        df = df.groupby('id').tail(8).reset_index(drop=True)
        df['session_i'] = df.groupby('id').cumcount() + 1
        df = df[df['session_i'] != 8]
    else:
        df = df.groupby('id').tail(7).reset_index(drop=True)
        df['session_i'] = df.groupby('id').cumcount() + 1
    
    df['peso_relativo'] = df['peso'] / df['alvo']


    fig, axes = plt.subplots(6, 3, figsize=(6, 6))
    axes = axes.flatten()
    for i, ax in enumerate(axes):

        df_rato = df[df['id'] == i + 1].copy()
        ax.scatter(df_rato['session_i'], df_rato['peso_relativo'], color='black', marker='s')
        ax.plot(df_rato['session_i'], df_rato['peso_relativo'], color='black', linewidth=1)

        sessions_nan = df_rato.loc[df_rato['peso'].isna(), 'session_i']
        for nan in sessions_nan:
            ax.text(nan, 1, '?')

        peso_alvo = df_rato['alvo'].iloc[0]
        peso_alvo_txt = f'peso alvo = {peso_alvo:.0f}' if i == 0 else f'{peso_alvo:.0f}'
        ax.text(7.5, 0.8, peso_alvo_txt, va='bottom', ha='right')

        n_rato = f'rato n°{i+1}' if i == 0 else f'{i+1}'
        ax.text(0.5, 1, n_rato, va='top', ha='center', transform=ax.transAxes)

        ax.set_ylim(0.8, 1.2)
        ax.set_xlim(0.5, 7.5)

        if df_rato['peso'].min() < df_rato['alvo'].min():
            ax.set_facecolor("#BDE99E")

        ax.set_xticks(range(1, 8))
        ax.set_xticklabels([])
        if i == 17:
            dias = pd.to_datetime(df_rato['data']).dt.strftime('%d')
            ax.set_xticklabels(dias)

        if i == 0:
            ax.set_yticks([0.8, 1, 1.2])
        else:
            ax.set_yticks([])

        ax.axhline(1, ls='--', color='gray')

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    
    fig.supylabel('Peso relativo ao alvo (peso / peso alvo)')
    fig.tight_layout()
    for OUTPUT_PATH in OUTPUTS_PATHS:
        plt.savefig(OUTPUT_PATH / 'peso_alvo.png', dpi=400)    
    
    if show_plot:
        plt.show()

    plt.close()

def exportar_excel(df):
    df = df.copy()
    df = df.dropna()

    pivot = df.pivot_table(values='peso', index='id', columns='data')

    pivot = pivot.sort_index(axis=1, ascending=False)
    
    pivot = pivot.reset_index()

    pivot.columns.name = None
    pivot.columns = [
        'id' if column == 'id' else pd.Timestamp(column).strftime('%d/%m')
        for column in pivot.columns
    ]
    for OUTPUT_PATH in OUTPUTS_PATHS:
        pivot.to_excel(OUTPUT_PATH / 'pesos.xlsx', index=False)

    return pivot

def individual(df, n, last=7, show_plot=False):
    df = df.copy()
    df = df.dropna()


    df['data'] = pd.to_datetime(df['data'])
    df = df.dropna(subset='peso')

    df = df.sort_values(by=['id', 'data']).reset_index(drop=True)
    df = df.groupby('id').tail(last).reset_index(drop=True)
    df['session_i'] = df.groupby('id').cumcount() + 1

    peso_max = __roundup(df['peso'].max())
    peso_min = __rounddown(df['peso'].min())

    fig, ax = plt.subplots(1, 1, figsize=(6, 6))

    df_rato = df[df['id'] == n].copy()
    ax.scatter(df_rato['session_i'], df_rato['peso'], color='black', marker='s')
    ax.plot(df_rato['session_i'], df_rato['peso'], color='black', linewidth=1)

    sessions_nan = df_rato.loc[df_rato['peso'].isna(), 'session_i']
    for nan in sessions_nan:
        ax.text(nan, 1, '?')

    n_rato = f'rato n°{n}' 
    ax.text(0.5, 1, n_rato, va='top', ha='center', transform=ax.transAxes)

    ax.set_ylim(peso_min, peso_max)
    ax.set_xlim(0.5, 7.5)


    dias = pd.to_datetime(df_rato['data']).dt.strftime('%d')
    ax.set_xticks(range(1, 8))
    ax.set_xticklabels(dias)
    ax.set_xlabel('Dia')


    ax.axhline(1, ls='--', color='gray')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    fig.supylabel('Peso (g)')
    fig.tight_layout()
    for OUTPUT_PATH in OUTPUTS_PATHS:
        plt.savefig(OUTPUT_PATH / 'peso_individual.png', dpi=400)    
    
    if show_plot:
        plt.show()

    plt.close()



if __name__ == '__main__':
    from src.io.limpeza_forms_pesagem import clean_sheet
    df = clean_sheet()
    estabilidade_de_peso(df, show_plot=True)
    evolucao_peso(df, show_plot=True)
    peso_alvo(df, show_plot=True, exclude_last=False)
    individual(df, n = 15, show_plot=True)
    exportar_excel(df)