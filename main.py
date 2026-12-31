print('Inicializando rotina de análises...')

import os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
passos_totais = 10


largura_terminal = 60

INPUT_FOLDER = Path(os.environ.get('INPUT'))
enviar_por_email = False


from limpeza import clean_sheet
from analises_saude import estabilidade_de_peso, evolucao_peso, peso_alvo, exportar_excel
from enviar_email import enviar_relatorio
from leitura_abet import ler_abet_folder
from analise_performance import cumulative_rewards, last_five_sessions_ind, tidy_dataframe

# ==================== RELATÓRIO DE SAÚDE ====================
print(f'[1/{passos_totais}] Importando dataframe de saúde')
health_df = clean_sheet()
print(health_df.tail())
print(health_df.info())

print()
print(f'Importação Concluída!')
print()
print(' RELATÓRIO DE SAÚDE '.center(largura_terminal, '='))

print(f'[2/{passos_totais}] Estabilidade de Peso')
estabilidade_de_peso(health_df, show_plot=False)
print(f'[3/{passos_totais}] Evolução de Peso')
evolucao_peso(health_df, show_plot=False)
print(f'[4/{passos_totais}] Peso Alvo')
peso_alvo(health_df, show_plot=False, exclude_last=False)
print(f'[5/{passos_totais}] Exportar Excel')
exportar_excel(health_df)
if enviar_por_email:
    print(f'[6/{passos_totais}] Enviando relatório por e-mail')
    enviar_relatorio()
else:
    print(f'[6/{passos_totais}] Pulando envio de relatório')

print()
print(f'Rotina de Saúde Concluída')
print()

# ================= RELATÓRIO DE PERFORMANCE =================
print(' RELATÓRIO DE PERFORMANCE '.center(largura_terminal, '='))
print(f'[7/{passos_totais}] Lendo dados de input')
raw_dfs = ler_abet_folder(INPUT_FOLDER)
arrays_df = raw_dfs['arrays']

print(f'[8/{passos_totais}] Gerando graficos de frequência acumulada ')
cumulative_rewards(arrays_df)

print(f'[9/{passos_totais}] Exportando resumo de sessão')
session_df, ___ = tidy_dataframe(raw_dfs['arrays'])

print(f'[10/{passos_totais}] Relatório de performance individual das últimas cinco sessões')

last_five_sessions_ind(session_df)
print(''.center(largura_terminal, '='))
print()
print('Rotina Concluída')
print()
