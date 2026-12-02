# %% 
import pandas as pd
import numpy as np
from capacidades import excel_modelo 
# %%
from etl_eventim import etl_event
from etl_pipedrive import etl_pipe
from etl_ticketmaster import etl_master

def consolidar(nome, caminho, data, qual_ticketeira, id):
        # %% PEGA O EXCEL MODELO DA PLANILHA RELATORIOS PREMIUM 
        df = excel_modelo()
        df['Número'] = df['Número'].astype(str)

        # %% PEGA O DF DO QUE VEM DO BANCO DE DADOS COM CATERING E TIPOS
        gsh = etl_pipe(data)
        gsh['Número'] = gsh['Número'].astype(str)
        # %% SE FOR ESCOLHIDO EVENTIM ESSE IF FILTAR PARA CHAMAR APENAS A FUNÇÃO DE EVENTIM  
        if qual_ticketeira == 'eventim':
                ticket = etl_event(caminho)
                ticket['Número'] = ticket['Número'].astype(str)
                # JUNTA O DF DO MODELO COM O DA TICKETEIRA 
                df_ticket = pd.merge(df,ticket,on='Número',how='outer')

        # SE FOR ESCOLHIDO TICKETMASTER ESSE IF FILTAR PARA CHAMAR APENAS A FUNÇÃO DE TICKETMASTER  
        elif qual_ticketeira == 'ticketmaster':
                ticket = etl_master(caminho)
                ticket['Número'] = ticket['Número'].astype(str)
                # JUNTA O DF DO MODELO COM O DA TICKETEIRA      
                df_ticket = pd.merge(df,ticket,on='Número',how='outer')

        # %% SE NAO FOR EVENTIM OU TICKETMASTER OU SE FOR DE JOGO ELE IGINORA TUDO E FAZ SEM TICKETEIRA 
        elif qual_ticketeira == 'outros':
                ticket = pd.DataFrame({"Número":['-'],"Ingressos":[0],'PISTA  PREMIUM ':[0],'Cad. Inferior ':[0]})
                ticket['Número'] = ticket['Número'].astype(str)
                # JUNTA O DF DO MODELO COM O DE UM VAZIO
                df_ticket = pd.merge(df,ticket,on='Número',how='outer')

        # %% JUNTA O DATA FRAME RESULTANTE COM O DA GSH DO BANCO
        df_ticket_gsh = pd.merge(df_ticket, gsh, on='Número', how='outer')
        df_ticket_gsh
        
        # %%MOVE A COLUNA STATUS PARA O FIM DA TABELA
        df_final = df_ticket_gsh[[i for i in df_ticket_gsh if i != 'Status']+['Status']]

        # TUDO QUE FOR VALOR 0 É NUDADO PARA NA 
        df_final = df_final.replace(0,np.nan)
        # %% SE OUVER ALGUM VALOR EM INGRSSOS PISTA CADEIRA PACOTES OU TIPOS VIRA STATUS ABERTO
        df_final.loc[
                (df_final['Ingressos'].notna())|
                (df_final['PISTA  PREMIUM '].notna())|
                (df_final['Cad. Inferior '].notna())|
                (df_final['Pacotes'].notna()),'Status'
                ] = 'Aberto'
        # %% MUDA OS VALORES DAS COLUNAS EM TODAS AS LINHAS PARA O NOME DO EVENTO DATA DO EVENTO E ID DO EVENTO 
        df_final['Evento'] = nome
        df_final['Data Evento '] = data
        df_final['ID'] = id

        # %% GERA O EXCEL FINAL NA MESMA PASTA QUE OS CODIGOS 
        df_final.to_excel('Relatorio_Premium_pre.xlsx')
        # %% RETORNA SUCESSO ?
        return "sucesso"