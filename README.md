# Gerenciamento de Laboratório Operante
O projeto tem como objetivo facilitar o gerenciamento de laboratório durante a condução de um experimento operante. Para isso, os algoritimos centralizam análises de saúde e de performance dos animais. Espera-se que o sistema promova o cuidado com a saúde dos animais e a reprodutibilidade das análises operantes.

## Controle de saúde de ratos
Automatização de relatórios de saúde de ratos no biotério do laboratório de psicologia da UNESP Bauru. Os responsáveis pelos animais preenchem um formulário do Google diário com informações de peso e saúde para cada animal. O algoritmo limpa os dados do formulário, realiza análises e envia para os cuidadores e supervisores que trabalham no laboratório quando solicitado. 

## Análises de performance
Automatização das análises de performance do projeto. As sessões são conduzidas em uma caixa operante da marca Lafayette (ABET II). Após o final da sessão, os dados são exportados para uma pasta Dropbox. O algoritmo automatiza a limpeza das sessões, manipulação dos dados e análises estatisiticas. Objetiva-se aumentar a reduzir erros manuais e padronizar as análises diárias durante a condução do experimento. 

_Esse projeto está sendo realizado com o apoio da Fundação de Amparo à Pesquisa do Estado de São Paulo (FAPESP). Nº de processo: 2023/14458-0_

## Status do Projeto
**Em andamento** ![65%](https://geps.dev/progress/85?barColor=32a852)

## Para fazer
Saúde dos animais
- [X] Formulário Google para coleta diária;
- [x] Limpeza de dados dos formulários;
- [x] Análises automatizadas;
- [x] Geração de relatórios diários;
- [x] Envio de relatórios para cuidadores via e-mail;
- [ ] Refinamento das análises.

Análise de dados
- [X] Integração com Dropbox para importação facilitada;
- [X] Acompanhamento individual da aquisição da tarefa;
- [x] Graficos de frequência acumulada para todas as sessões;
- [x] Exportação simultânea das análises para pasta local e Google Drive compartilhado;
- [x] Painel de acompanhamento de progresso durante pré-treino;
- [ ] Acompanhamento de estabilidade durante treino;
- [ ] Modelo bayesiano para inferência de distribuição dos Intervalos Entre Respostas (IRTs);
- [ ] Comparações entre grupos durante o teste;
- [ ] Refinamento das análises.

