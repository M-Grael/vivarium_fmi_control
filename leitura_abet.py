"""
Uma função só: lê uma pasta que pode conter a exportação de tabelas cruas
do ABET II (tbl_Data.csv, tbl_Schedules.csv, tbl_Schedule_Notes.csv) e/ou
arquivos de sessão avulsos (exportados pelo Data Viewer, um .csv por
sessão), e devolve três DataFrames tidy ligados por SessionId:

    sessoes  -> 1 linha por sessão
    eventos  -> 1 linha por (evento, argumento)
    arrays   -> 1 linha por elemento de array (IRT_Array, Latency_Array, etc.)

Uso:
    from ler_pasta_abet import ler_pasta_abet
    sessoes, eventos, arrays = ler_pasta_abet(r"C:\\Users\\mggra\\Dropbox\\exports_abet")
"""

from pathlib import Path
import pandas as pd

COLUNAS_EVENTO = [
    "Evnt_Time", "Evnt_ID", "Evnt_Name", "Item_Name", "Alias_Name",
    "Group_ID", "Num_Args",
    "Arg1_Name", "Arg1_Value", "Arg2_Name", "Arg2_Value",
    "Arg3_Name", "Arg3_Value", "Arg4_Name", "Arg4_Value",
    "Arg5_Name", "Arg5_Value",
]


# ---------------------------------------------------------------- utils

def _virgula_para_ponto(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def _tem_letra(texto: str) -> bool:
    return any(c.isalpha() for c in str(texto))


def _parece_nome(token: str) -> bool:
    """Campo de nome (Evnt_Name, ArgN_Name): vazio ou com letra, nunca número puro."""
    return token == "" or _tem_letra(token)


# ---------------------- leitura de arquivo de sessão avulso (Data Viewer)

def _corrigir_linha(tokens: list[str]) -> list[str]:
    """
    Nos arquivos de sessão avulsos, números fracionários (tempo, duração)
    são gravados com vírgula decimal SEM ASPAS, o que quebra a contagem
    de colunas do CSV. Esta função desfaz isso: como nomes de evento e
    de argumento sempre têm letra e valores nunca têm, dá para saber com
    certeza se um campo numérico foi partido ao meio pela vírgula.
    """
    n = len(COLUNAS_EVENTO)
    if len(tokens) == n:
        return tokens

    saida, i, idx = [], 0, 0
    idx_arg_values = [8, 10, 12, 14, 16]

    while idx < n:
        token = tokens[i]

        if idx == 0:  # Evnt_Time: confirma olhando Evnt_ID e Evnt_Name à frente
            candidato_id = tokens[i + 1]
            candidato_nome = tokens[i + 2] if i + 2 < len(tokens) else ""
            if candidato_id.isdigit() and _tem_letra(candidato_nome):
                saida.append(token); i += 1
            else:
                saida.append(f"{token}.{candidato_id}"); i += 2

        elif idx in idx_arg_values:
            if idx == n - 1:  # último campo da linha: sobra = fração
                resto = tokens[i:]
                saida.append(".".join(resto) if len(resto) > 1 else resto[0])
                i = len(tokens)
            else:
                proximo = tokens[i + 1] if i + 1 < len(tokens) else ""
                if token.isdigit() and not _parece_nome(proximo):
                    saida.append(f"{token}.{proximo}"); i += 2
                else:
                    saida.append(token); i += 1
        else:
            saida.append(token); i += 1

        idx += 1

    return saida


def _ler_sessao_avulsa(caminho: Path) -> tuple[dict, pd.DataFrame]:
    with open(caminho, encoding="utf-8-sig", errors="replace") as f:
        linhas = [l.rstrip("\r\n") for l in f]

    idx_sep = next(i for i, l in enumerate(linhas) if l.strip() == "----------")

    metadados = {}
    for linha in linhas[1:idx_sep]:
        if linha.strip():
            nome, _, valor = linha.partition(",")
            metadados[nome] = valor
    metadados["ArquivoOrigem"] = caminho.name

    linhas_evento = [l for l in linhas[idx_sep + 2:] if l.strip()]
    corrigidas = [_corrigir_linha(l.split(",")) for l in linhas_evento]
    eventos = pd.DataFrame(corrigidas, columns=COLUNAS_EVENTO)

    return metadados, eventos


# -------------------------- leitura do dump de tabelas cruas (tbl_*.csv)

def _ler_base_tabelas(pasta: Path) -> tuple[list[dict], pd.DataFrame]:
    """
    Lê tbl_Schedules.csv + tbl_Schedule_Notes.csv + tbl_Data.csv (se
    existirem) e devolve no mesmo formato que _ler_sessao_avulsa: uma
    lista de metadados por sessão e uma tabela de eventos no layout
    comum COLUNAS_EVENTO.
    """
    caminho_sched = pasta / "tbl_Schedules.csv"
    if not caminho_sched.exists():
        return [], pd.DataFrame(columns=["SID"] + COLUNAS_EVENTO)

    sched = pd.read_csv(caminho_sched, dtype=str, keep_default_na=False)
    notas = (
        pd.read_csv(pasta / "tbl_Schedule_Notes.csv", dtype=str, keep_default_na=False)
        if (pasta / "tbl_Schedule_Notes.csv").exists()
        else pd.DataFrame(columns=["SID", "NName", "NValue"])
    )
    dados = (
        pd.read_csv(pasta / "tbl_Data.csv", dtype=str, keep_default_na=False)
        if (pasta / "tbl_Data.csv").exists()
        else pd.DataFrame()
    )

    # metadados: tbl_Schedules + tbl_Schedule_Notes (pivotada) por SID
    notas_largas = (
        notas.pivot_table(index="SID", columns="NName", values="NValue", aggfunc="first")
        if not notas.empty else pd.DataFrame()
    )
    metadados_df = sched.merge(notas_largas, on="SID", how="left") if not notas_largas.empty else sched

    lista_metadados = []
    for linha in metadados_df.to_dict(orient="records"):
        meta = {
            "SessionId": f"tbl:{linha['SID']}",  # prefixo evita colisão com SessionId de sessão avulsa
            "Schedule": linha.get("SName"),
            "Environment": linha.get("SEnviro"),
            "MachineName": linha.get("SMachineName"),
            "Date/Time": linha.get("SRunDate"),
            "Animal ID": linha.get("Animal ID"),
            "Experiment": linha.get("Experiment"),
            "User": linha.get("User"),
            "Application_Version": linha.get("Application_Version"),
            "Schedule_Description": linha.get("Schedule_Description"),
            "Schedule_Start_Time": linha.get("Schedule_Start_Time"),
            "Max_Number_Trials": linha.get("Max_Number_Trials"),
            "Max_Schedule_Time": linha.get("Max_Schedule_Time"),
            "ArquivoOrigem": "tbl_Data.csv",
            "_SID_original": linha["SID"],
        }
        lista_metadados.append(meta)

    # eventos: tbl_Data.csv renomeado para o layout comum COLUNAS_EVENTO
    if dados.empty:
        eventos = pd.DataFrame(columns=["SID"] + COLUNAS_EVENTO)
    else:
        mapa_colunas = {
            "DTime": "Evnt_Time", "DEvent": "Evnt_ID", "DEventText": "Evnt_Name",
            "DEffectText": "Item_Name", "DAltText": "Alias_Name", "DGroup": "Group_ID",
            "DArgCount": "Num_Args",
            "DText1": "Arg1_Name", "DValue1": "Arg1_Value",
            "DText2": "Arg2_Name", "DValue2": "Arg2_Value",
            "DText3": "Arg3_Name", "DValue3": "Arg3_Value",
            "DText4": "Arg4_Name", "DValue4": "Arg4_Value",
            "DText5": "Arg5_Name", "DValue5": "Arg5_Value",
        }
        eventos = dados.rename(columns=mapa_colunas)[["SID"] + COLUNAS_EVENTO].copy()
        eventos["SID"] = "tbl:" + eventos["SID"]

    return lista_metadados, eventos


# --------------------------------------------------------- montagem final

def _derreter_argumentos(eventos_largos: pd.DataFrame) -> pd.DataFrame:
    """Transforma Arg1_Name/Value..Arg5_Name/Value em formato tidy (1 linha por argumento)."""
    base_cols = ["EventoId", "Evnt_Time", "Evnt_ID", "Evnt_Name", "Item_Name", "Alias_Name", "Group_ID"]
    base = eventos_largos[base_cols]

    partes = []
    for n in range(1, 6):
        col_nome, col_valor = f"Arg{n}_Name", f"Arg{n}_Value"
        parte = base.copy()
        parte["ArgNome"] = eventos_largos[col_nome]
        parte["ArgValor"] = eventos_largos[col_valor]
        partes.append(parte[eventos_largos[col_nome].notna() & (eventos_largos[col_nome] != "")])

    longo = pd.concat(partes, ignore_index=True)
    sem_args = base[~base["EventoId"].isin(longo["EventoId"])].copy()
    sem_args["ArgNome"] = pd.NA
    sem_args["ArgValor"] = pd.NA
    return pd.concat([longo, sem_args], ignore_index=True).sort_values("EventoId").reset_index(drop=True)


def ler_pasta_abet(pasta: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Lê tudo que encontrar em `pasta` — a exportação de tabelas cruas
    (tbl_*.csv) e/ou arquivos de sessão avulsos do Data Viewer — e
    devolve (sessoes, eventos, arrays), três DataFrames tidy ligados
    por SessionId.
    """
    pasta = Path(pasta)

    todos_metadados: list[dict] = []
    todos_eventos_largos: list[pd.DataFrame] = []  # cada um já com coluna SessionId
    proximo_evento_id = 1

    # 1) base de tabelas cruas (tbl_*.csv), se existir
    metadados_tbl, eventos_tbl = _ler_base_tabelas(pasta)
    todos_metadados.extend(metadados_tbl)
    if not eventos_tbl.empty:
        eventos_tbl = eventos_tbl.rename(columns={"SID": "SessionId"})
        todos_eventos_largos.append(eventos_tbl)

    # 2) sessões avulsas (Data Viewer), uma por arquivo
    for arquivo in sorted(pasta.glob("*.csv")):
        if arquivo.name.startswith("tbl_"):
            continue
        with open(arquivo, encoding="utf-8-sig", errors="replace") as f:
            primeiras_linhas = [next(f, "") for _ in range(25)]
        if not any(l.strip() == "----------" for l in primeiras_linhas):
            continue  # não é um arquivo de sessão reconhecível, ignora

        meta, eventos = _ler_sessao_avulsa(arquivo)
        meta["_SID_original"] = meta["SessionId"]
        todos_metadados.append(meta)
        eventos = eventos.copy()
        eventos["SessionId"] = meta["SessionId"]
        todos_eventos_largos.append(eventos)

    # --- sessoes ---
    sessoes = pd.DataFrame(todos_metadados)

    # --- junta todos os eventos largos, atribui EventoId global, tipa colunas ---
    eventos_largos = (
        pd.concat(todos_eventos_largos, ignore_index=True)
        if todos_eventos_largos
        else pd.DataFrame(columns=["SessionId"] + COLUNAS_EVENTO)
    )
    eventos_largos["Evnt_Time"] = _virgula_para_ponto(eventos_largos["Evnt_Time"])
    for col in ("Evnt_ID", "Group_ID", "Num_Args"):
        eventos_largos[col] = pd.to_numeric(eventos_largos[col], errors="coerce").astype("Int64")
    for col in ("Arg1_Value", "Arg2_Value", "Arg3_Value", "Arg4_Value", "Arg5_Value"):
        eventos_largos[col] = _virgula_para_ponto(eventos_largos[col])
    eventos_largos["EventoId"] = range(1, len(eventos_largos) + 1)

    # --- arrays: linhas "Add to array" ---
    arr = eventos_largos[eventos_largos["Evnt_Name"] == "Add to array"]
    arrays = pd.DataFrame({
        "SessionId": arr["SessionId"].values,
        "ArrayName": arr["Item_Name"].values,
        "Posicao": arr["Arg1_Value"].astype(int).values,
        "Valor": arr["Arg2_Value"].values,
        "Evnt_Time": arr["Evnt_Time"].values,
    }) if not arr.empty else pd.DataFrame(columns=["SessionId", "ArrayName", "Posicao", "Valor", "Evnt_Time"])

    # --- eventos: tudo menos "Add to array", com argumentos em formato tidy ---
    comportamentais = eventos_largos[eventos_largos["Evnt_Name"] != "Add to array"]
    eventos = _derreter_argumentos(comportamentais)
    eventos["SessionId"] = comportamentais.set_index("EventoId")["SessionId"].reindex(eventos["EventoId"]).values
    eventos = eventos[["EventoId", "SessionId", "Evnt_Time", "Evnt_ID", "Evnt_Name",
                        "Item_Name", "Alias_Name", "Group_ID", "ArgNome", "ArgValor"]]

    return sessoes, eventos, arrays


if __name__ == "__main__":
    import sys

    pasta_entrada = Path(r"C:\Users\mggra\Dropbox")
    sessoes, eventos, arrays = ler_pasta_abet(pasta_entrada)
    print("sessoes:", sessoes.shape)
    print(sessoes)
    print("\neventos:", eventos.shape)
    print(eventos.head(10))
    print("\narrays:", arrays.shape)
    print(arrays.head(10))

    print(sessoes['Animal ID'].unique())
    
   