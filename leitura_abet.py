from pathlib import Path

import pandas as pd

CHAVES = ["sid", "subject", "session", "start", "schedule",
          "fmi_requirement", "trials", "correct_trials", 
          "lever_presses"]


def _numero(serie):
    """Converte texto com vírgula decimal em número."""
    return pd.to_numeric(serie.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def _ler_dados(folder_path):
    dados = pd.read_csv(folder_path / "tbl_Data.csv", low_memory=False)
    for coluna in ["DTime", "DValue1", "DValue2"]:
        dados[coluna] = _numero(dados[coluna])
    # o arquivo não vem em ordem cronológica
    return dados.sort_values(["SID", "DTime", "DAuto"], ignore_index=True)


def _valor_final(dados, variavel):
    """Último valor registrado da variável em cada SID."""
    v = dados[(dados["DEventText"] == "Variable Event") & (dados["DEffectText"] == variavel)]
    return _numero(v["DValue1"]).groupby(v["SID"]).last()


def _montar_sessoes(dados, notas, schedules):
    notas = notas.pivot(index="SID", columns="NName", values="NValue")
    ses = pd.DataFrame(index=notas.index)
    ses["subject"] = notas["Animal ID"].astype(int)
    ses["start"] = pd.to_datetime(notas["Schedule_Start_Time"])
    ses["fase"] = notas["Notes"]

    schedules = schedules.set_index("SID")
    ses["schedule"] = schedules["SName"]
    ses["caixa"] = schedules["SEnviro"]

    ses["fmi_requirement"] = _valor_final(dados, "FMI_Requirement")
    ses["trials"] = _valor_final(dados, "_Trial_Counter").astype("Int64")
    ses["correct_trials"] = _valor_final(dados, "Correct_Trials").astype("Int64")
    ses["lever_presses"] = _valor_final(dados, "Lever_Presses").astype("Int64")

    # sessão = ordem do sid dentro de cada subject (1, 2, 3...)
    ses = ses.sort_index()
    ses.insert(1, "session", ses.groupby("subject").cumcount() + 1)

    return (ses.rename_axis("sid").reset_index()
               .sort_values(["subject", "start"], ignore_index=True))


def _montar_eventos(dados, sessoes):
    eventos = dados.rename(columns={
        "SID": "sid", "DTime": "tempo_s", "DAuto": "ordem", "DEvent": "cod_evento",
        "DEventText": "tipo_evento", "DEffectText": "nome_evento", "DGroup": "grupo",
    })
    colunas = ["sid", "tempo_s", "ordem", "cod_evento", "tipo_evento", "nome_evento",
               "grupo", "DText1", "DValue1", "DText2", "DValue2"]
    return sessoes[CHAVES].merge(eventos[colunas], on="sid", validate="one_to_many")


def _montar_arrays(dados, sessoes):
    a = dados[dados["DEventText"] == "Add to array"]
    arrays = pd.DataFrame({
        "sid": a["SID"],
        "array": a["DEffectText"],
        "indice": _numero(a["DValue1"]).astype(int),
        "valor_s": _numero(a["DValue2"]),
        "tempo_s": a["DTime"],
    }).sort_values(["sid", "array", "indice"])
    return sessoes[CHAVES].merge(arrays, on="sid", validate="one_to_many")


def ler_abet_folder(folder_path):
    """Lê os CSVs do ABET II de uma pasta.

    Retorna um dicionário com os DataFrames 'sessoes', 'eventos', 'arrays'
    e 'schedules' (tbl_Schedules.csv sem alterações).
    """
    folder_path = Path(folder_path)
    dados = _ler_dados(folder_path)
    notas = pd.read_csv(folder_path / "tbl_Schedule_Notes.csv")

    schedules = pd.read_csv(folder_path / "tbl_Schedules.csv")

    sessoes = _montar_sessoes(dados, notas, schedules)
    return {
        "sessoes": sessoes,
        "eventos": _montar_eventos(dados, sessoes),
        "arrays": _montar_arrays(dados, sessoes),
        "schedules": schedules,
    }


if __name__ == "__main__":
    folder_path = Path(r"C:\Users\mggra\Dropbox")
    dfs = ler_abet_folder(folder_path)
    for nome, df in dfs.items():
        print(f"\n--- {nome} ---")
        print(df)

    print(dfs["sessoes"][["sid", "subject", "session", "trials", "correct_trials", "lever_presses"]].to_string())
    print(dfs["arrays"][["sid", "subject", "session", "trials", "correct_trials", "lever_presses"]].columns)