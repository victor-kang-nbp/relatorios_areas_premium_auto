# %%
import pandas as pd 
from pathlib import Path 
from capacidades import nome_evento
from depara import de_para_master
def etl_master(caminho):
    # %%  LE O XLSX QUE TEM O MESMO NOME QUE NA TABELA RELATORIO_PREMIUM ({MODELO})
    path_master = Path(caminho)

    master = pd.read_excel(path_master,  engine='openpyxl', sheet_name='Query result')

    # %% DROP COLUNAS DESNECESSARIAS 
    master_df = master.drop(columns=['event','show'])

    # %% CRIA UM DF NOVO A APARTIR DO ANTIGO  
    linhas_novas = []
    linhas_velhas = []

    for index , linha in master_df.iterrows():
        camarote = linha['section']
        if 'Cam. Com ' in linha['sector']:
            ingresso = linha['issued']
            cadeira = 0
            pista = 0
            linhas_velhas.append(camarote)
        elif 'Cadeira' in linha['sector']:
            ingresso = 0
            cadeira = linha['issued']
            pista = 0
            linhas_velhas.append(camarote)
        elif 'Pista' in linha['sector']:
            ingresso = 0
            cadeira = 0
            pista = linha['issued']
            linhas_velhas.append(camarote)
        else:
            continue
        linhas_novas.append({'Número':camarote,
                            'Ingressos':ingresso,
                            'PISTA  PREMIUM ':pista,
                            'Cad. Inferior ':cadeira})

    master_novo = pd.DataFrame(linhas_novas)


    # %% TIRA O CAM DO COMESSO DAS NOMENCLTURAS DOS CAMAROTES 
    master_novo['Número'] = master_novo['Número'].str.replace('CAM ','',case=False, regex=False)

    # %% IMPORTA O DICIONARIO DE DEPARA
    depara = de_para_master()
    master_depara = master_novo.copy()
    master_depara['Número'] = master_depara['Número'].replace(depara)

    # %% AGRUPA AS LINHAS SOMANDO OS VALORES DAS COLUNAS
    master_groupby = master_depara.groupby('Número', as_index=False).sum()

    # %% FUNÇÃO PARA REALIZAR A CONEXÃO

    return master_groupby