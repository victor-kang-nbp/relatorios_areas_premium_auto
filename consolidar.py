# %% 
import pandas as pd
import numpy as np
from capacidades import excel_modelo 
# %%
from etl_eventim import etl_event
from etl_pipedrive import etl_pipe
from etl_ticketmaster import etl_master

def consolidar(nome, caminho, data, qual_ticketeira, id):
        # %%
        df = excel_modelo()
        df['Número'] = df['Número'].astype(str)

        # %%
        gsh = etl_pipe(data)
        gsh['Número'] = gsh['Número'].astype(str)
        # %%        
        if qual_ticketeira == 'eventim':
                ticket = etl_event(caminho)
                ticket['Número'] = ticket['Número'].astype(str)
                df_ticket = pd.merge(df,ticket,on='Número',how='outer')

        elif qual_ticketeira == 'ticketmaster':
                ticket = etl_master(caminho)
                ticket['Número'] = ticket['Número'].astype(str)        
                df_ticket = pd.merge(df,ticket,on='Número',how='outer')

        elif qual_ticketeira == 'outros':
                ticket = pd.DataFrame({"Número":['-'],"Ingressos":[0],'PISTA  PREMIUM ':[0],'Cad. Inferior ':[0]})
                ticket['Número'] = ticket['Número'].astype(str) 
                df_ticket = pd.merge(df,ticket,on='Número',how='outer')

        # %%
        df_ticket_gsh = pd.merge(df_ticket, gsh, on='Número', how='outer')
        df_ticket_gsh
        
        # %%
        df_final = df_ticket_gsh[[i for i in df_ticket_gsh if i != 'Status']+['Status']]


        df_final = df_final.replace(0,np.nan)
        # %%
        df_final.loc[
                (df_final['Ingressos'].notna())|
                (df_final['PISTA  PREMIUM '].notna())|
                (df_final['Cad. Inferior '].notna())|
                (df_final['Pacotes'].notna()),'Status'
                ] = 'Aberto'
        # %% 
        df_final['Evento'] = nome
        df_final['Data Evento '] = data
        df_final['ID'] = id

        # %%
        df_final.to_excel('Relatorio_Premium_pre.xlsx')
        # %%
        # %%
        return "sucesso"