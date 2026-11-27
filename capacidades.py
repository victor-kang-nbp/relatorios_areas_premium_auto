# %% 
import pandas as pd 
from sharepoint import sharepoint_header , sharepoint_link , sharepoint_request

# %% PEGA A TABELA RELATORIO_PREMIUM NO SHAREPOINT JA MUDAR O EVETO NELA 
tolken = sharepoint_header()
url = sharepoint_link('https://wtorre.sharepoint.com/:x:/r/sites/DadosAZP/_layouts/15/Doc.aspx?sourcedoc=%7B26DFA62F-06AD-4E5A-BF80-4CEF285158A6%7D&file=Relatorio_Premium.xlsx&action=default&mobileredirect=true&wdwpf=doclib-c',
                      tolken)
capacidades = sharepoint_request(url, tolken, 'Relatorio_Premium')

#capacidades = pd.read_excel('Relatorio_Premium.xlsx',sheet_name='Relatorio_Premium')
# %% DROPRA AS COLUNAS PARA SER ENVIAR AS O DF PARA EMPUTAR AS OUTRA COLUNAS  
CAPACIDADES = capacidades.drop(columns=['Ingressos',
                                        'PISTA  PREMIUM ',
                                        'Cad. Inferior ',
                                        'Pacotes',
                                        'Tipo Pacote'])
CAPACIDADES
# %% DF PARA INPUTAR AS COLUNAS DOS DADOS 
def excel_modelo():
    return CAPACIDADES

# %% EXTRAIR O NOME DO EVENTO DEM A DATA DELE NO CAMINHO 
nome = capacidades['Evento'].unique()
nome_str= str(nome[0]).split(' - ')
NOME = nome_str[0]

# %% STRING COM O NOME DO EVENTO PRESTAR ATENÇÃO NO 'ESPAÇO' - 'ESPAÇO'
def nome_evento():
    return NOME

# %% EXTRAIR A DATA DO EVENTO E EVIARA ELA COMO STRING PARA PODER IMCORPORAR O SQL QUERY
date = capacidades['Data Evento '].unique()
data = (str(date[0])).split()
DATA = data[0]

def data_evento():
    return DATA

# %% DROPA COLUNA DESNECESSARIAS 
COLUNAS_DESN = ['Evento',
                'Data Evento ',
                'ID',
                'Setor',
                'Nível',
                'Tipo',
                'Camarote_Cessionario',
                'Cessionário',
                'Ingressos',
                'PISTA  PREMIUM ',
                'Cad. Inferior ',
                'Pacotes',
                'Tipo Pacote',
                'Status'
]
capacidades_df = capacidades.drop(columns=COLUNAS_DESN)

# %%
CAPACIDADE = {}
for index, linha in capacidades_df.iterrows():
    CAPACIDADE[linha['Número']] = linha['Capacidade']

# %%
def capacidades():
    return CAPACIDADE