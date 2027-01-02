from config import *
import matplotlib
matplotlib.use('Agg')
passos_totais = 12

largura_terminal = 60

# ==================== CONFIGURAÇÕES ====================
RODAR_SAUDE = True
ENVIAR_EMAIL = False

RODAR_PERFORMANCE = True
EXPORTAR_EXCEL_RESUMO = False 
# =======================================================

from src.io.limpeza_forms_pesagem import clean_sheet
from src.analysis.analises_saude import estabilidade_de_peso, evolucao_peso, peso_alvo, exportar_excel
from src.notifications.enviar_email import enviar_relatorio
from src.io.leitura_abet import ler_abet_folder
from src.io.exportar_tidy_table import exportar_tidy_table
from src.analysis.pre_training import cumulative_rewards, last_five_sessions_ind, pre_training_progress
from src.analysis.session_summary import tidy_dataframe
from src.analysis.training import irts_during_training

def main():
    print('Iniciando rotina de análises...')
    
    # ==================== RELATÓRIO DE SAÚDE ====================
    print(f'[1/{passos_totais}] Importando dataframe de saúde')
    health_df = clean_sheet()

    print(health_df.tail())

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

    if ENVIAR_EMAIL:
        email_question = input(f'[6/{passos_totais}] Deseja enviar relatório de saúde por e-mail [Y/n]? ')
        if email_question.lower() in ['y', 'yes', 'sim', 's', 'por favor', 'pfvr']:
            print(f'Enviando relatório por e-mail')
            enviar_relatorio()
        else:
            print(f'Pulando envio de relatório')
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

    session_df, events_df = tidy_dataframe(raw_dfs['arrays'])

    if EXPORTAR_EXCEL_RESUMO:
        excel_resumo = input(f'[9/{passos_totais}] Exportar o excel com o resumo de sessão [Y/n]?\nAVISO: Pode levar algum tempo.\n')
        if excel_resumo.lower() in ['y', 'yes', 'sim', 's', 'por favor', 'pfvr']:
            print(f'Exportando resumo de sessão')
            exportar_tidy_table(session_df=session_df, events_df=events_df)
        else:
            print(f'Pulando envio de resumo')
    else:
        print(f'[9/{passos_totais}] Pulando envio de resumo')

    print(f'[10/{passos_totais}] Relatório de performance individual das últimas cinco sessões')
    last_five_sessions_ind(session_df)

    print(f'[11/{passos_totais}] Painel de progresso no pré-treino')
    pre_training_progress(arrays_df)

    print(f'[12/{passos_totais}] IRTs ordenandos durante o treino')
    irts_during_training(arrays_df)

    print(''.center(largura_terminal, '='))

    print()
    print('Rotina Concluída')
    print()

if __name__ == '__main__':
    main()
