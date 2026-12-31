import os
import smtplib
from datetime import date
from email.message import EmailMessage
from pathlib import Path

PATH_RESULTS = Path(os.environ['OUTPUT_LOCAL']) / 'health_control'

ARQUIVOS = [
    'diferenca_estabilidade.png',
    'ultimas_sete_pesagens.png',
    'peso_alvo.png',
    'pesos.xlsx',
]

def enviar_relatorio():
    import os
    from dotenv import load_dotenv

    load_dotenv(override=True)

    remetente = os.environ.get("EMAIL_REMETENTE", "").strip()
    senha = os.environ.get("EMAIL_SENHA", "").strip()
    destinatarios_raw = os.environ.get("EMAIL_DESTINATARIOS", "")

    if not remetente or not senha or not destinatarios_raw:
        raise ValueError("Configure EMAIL_REMETENTE, EMAIL_SENHA e EMAIL_DESTINATARIOS.")

    destinatarios = [
        email.strip()
        for email in destinatarios_raw.split(",")
        if email.strip()
    ]

    # Debug rápido para confirmar quem está na lista antes de enviar
    print("Enviando para:", destinatarios)

    hoje = date.today().strftime('%d/%m/%Y')

    msg = EmailMessage()
    msg['Subject'] = f'Relatório diário de pesagem e saúde dos animais - {hoje}'
    msg['From'] = remetente
    msg['To'] = ', '.join(destinatarios)
    msg.set_content(
        f'Olá amigos,\n\nSeguem em anexo as análises atualizadas de pesagem do dia {hoje}.\n'
    )

    for nome_arquivo in ARQUIVOS:
        caminho = PATH_RESULTS / nome_arquivo
        if not caminho.exists():
            print(f'Aviso: arquivo não encontrado: {caminho}')
            continue

        if caminho.suffix == '.png':
            maintype, subtype = 'image', 'png'
        elif caminho.suffix == '.xlsx':
            maintype, subtype = (
                'application',
                'vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            )
        else:
            maintype, subtype = 'application', 'octet-stream'

        with open(caminho, 'rb') as f:
            msg.add_attachment(
                f.read(),
                maintype=maintype,
                subtype=subtype,
                filename=nome_arquivo,
            )

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(remetente, senha)
        # Passa explicitamente a lista de destinatários para o servidor SMTP
        smtp.send_message(msg, from_addr=remetente, to_addrs=destinatarios)

    print(f'E-mail enviado com sucesso para {len(destinatarios)} destinatário(s)!')