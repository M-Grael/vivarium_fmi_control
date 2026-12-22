from pathlib import Path
from leitura_abet import ler_pasta_abet

pasta_entrada = Path(r"C:\Users\mggra\Dropbox")
sessoes, eventos, arrays = ler_pasta_abet(pasta_entrada)

print(arrays.info())
print(arrays.head())