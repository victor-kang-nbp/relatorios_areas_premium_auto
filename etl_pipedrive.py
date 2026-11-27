# %%
import pandas as pd
import numpy as np
import os
from dotenv import load_dotenv
import urllib
from sqlalchemy import create_engine
from capacidades import capacidades
from depara import de_para_pipedrive
from capacidades import data_evento


def etl_pipe(data):
    # %% BAIXANDO AS VARIAVEIS DE AMBIENTE COM USUARIO E SENHA 
    load_dotenv('config.env')

    # DEFININDO PARAMENTROS PARA CONECTAR COM O SQL
    server = os.getenv('server_sql')
    database = os.getenv('database_sql')
    username = os.getenv('username_sql')
    password = os.getenv('password_sql')
    driver = 'ODBC Driver 18 for SQL Server'

    # STRING PARA CONECTAR NO BANCO
    odbc_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=no;"
        f"Connection Timeout=300;"
    )

    # URLL DE CONEXÃO COM O BANCO SQL SERVER
    connection_string = f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(odbc_str)}"

    # CRIANDO ENGINE DE CONEXÃO SQLAlchemy 
    engine = create_engine(connection_string, fast_executemany=True)


    # %% PEGA A TABELA NO BANCO POR SELECT DE SQL USNADO A DATA DO EVENTO COMO FILTRO
    catering = pd.read_sql(
        f"SELECT  * FROM [BRONZE].[PIPEDRIVE_FATO_OPERACIONAL] Where [DATA EVENTO] like '{data}'", engine)

    # %% DROP DAS COLUNAS DESNECESSARIAS 
    COLUNAS_DESN = ['EVENTO',
                    'DATA EVENTO',
                    'PIPELINE_ID',
                    'HORA EVENTO',
                    'STATUS_CAMAROTE',
                    'POSSUI_EXTRA',
                    'ID_ORGANIZACAO']

    catering_df = catering.drop(columns=COLUNAS_DESN)

    # %% RENOMEASÃO DOS NOMES DAS COLUNAS 
    NOMES_COLUNAS = {
        'CAMAROTE':'Número',
        'QTD_PAX':'Pacotes',
        'PACOTE':'Tipo Pacote',
        'OBS_EXTRA':'extra'
    }

    catering_rename = catering_df.rename(columns=NOMES_COLUNAS)


    # %% TROCA NUMEROS 0 E ESCRITA NONE POR NULL MESMO
    catering_replace = catering_rename.replace({'Pacotes':{'nan':0},
                                                'Tipo Pacote':{'None':np.nan},
                                                'extra':{'None':np.nan}})

    # %% TRANSFORMA O TIPO DA COLUNA PARA NUMERICO
    catering_replace['Pacotes']= pd.to_numeric(catering_replace['Pacotes'])

    # %% IMPORTA CAPACIDADES DOS CAMAROTES 
    limites = capacidades()

    # %% SEPARA OS CAMAROTES AGRUPADOS COMO 366 A 368 E DISTRIBUI A SUA OCUPAÇÃO  
    novas_linhas = []
    linhas_velhas = []
    for index , linhas in catering_replace.iterrows():
        camarote = linhas['Número']
        pacote = linhas['Pacotes']
        tipo = linhas['Tipo Pacote']
        extra = linhas['extra']
        if '/' in camarote:
            linhas_velhas.append(camarote)
            numero = camarote.split('/')
            for i in range(int(numero[0]),int(numero[1])+1):
                if pacote <= 0:
                    novas_linhas.append({
                                    'Número': i ,
                                    'Pacotes': 0 , 
                                    'Tipo Pacote': tipo ,
                                    'extra':extra })                
                    continue
                n_pacotes = min(pacote,limites[i])

                novas_linhas.append({
                    'Número': i ,
                    'Pacotes': n_pacotes , 
                    'Tipo Pacote': tipo ,
                    'extra':extra })

                pacote -= n_pacotes
        else:
            continue

    novas_linhas_df = pd.DataFrame(novas_linhas)

    catering_extr = pd.concat([catering_replace,novas_linhas_df],ignore_index=False)
    catering_extr = catering_extr[~catering_extr['Número'].isin(linhas_velhas)]

    # %% DEPARA DAS NOEMCLATURAS DOS CAMAROTES 
    depara = de_para_pipedrive()
    catering_depara = catering_extr.copy()
    catering_depara['Número'] = catering_depara['Número'].replace(depara)

    # %% MUDANDO DE TIPO FLOAT PARA INT
    catering_depara['Pacotes'] = catering_depara['Pacotes'].astype(int)

    # %% SE NAO OUVER CATERING CONTRATADO MAS ITENS EXTRA POR FORA IRA APARECER NA COLUNA EXTRA CONSOLIDAR EM UM TIPO ITENS EXTRAS 
    catering_itens_extra = catering_depara.copy()

    catering_itens_extra.loc[(catering_itens_extra['extra'].notna()) 
                            & (catering_itens_extra['Tipo Pacote'].isna()),
                            'Tipo Pacote'] = 'Itens Extras'

    # %% DROP DA COLUNA EXTRA 
    catering_final = catering_itens_extra.drop(columns='extra')
    # %%

    return catering_final