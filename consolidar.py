# %% 
import pandas as pd
import numpy as np
from capacidades import excel_modelo 
# %%
from etl_eventim import etl_event
from etl_pipedrive import etl_pipe
# %%
df = excel_modelo()
df['Número'] = df['Número'].astype(str)

# %%
eventim = etl_event()
eventim['Número'] = eventim['Número'].astype(str)
# %%
gsh = etl_pipe()
gsh['Número'] = gsh['Número'].astype(str)
# %%
df_eventim = pd.merge(df,eventim,on='Número',how='outer')
df_eventim
# %%
df_eventim_gsh = pd.merge(df_eventim, gsh, on='Número', how='outer')
df_eventim_gsh
# %%
df_eventim_gsh.head(30)
# %%
df_final = df_eventim_gsh[[i for i in df_eventim_gsh if i != 'Status']+['Status']]

# %%
#colunas = ['Ingressos','PISTA  PREMIUM ','Cad. Inferior ','Pacotes','Tipo Pacote']
#for i in colunas:
#    df_final[i] = df_final[i].replace('0',np.nan)
df_final = df_final.replace(0,np.nan)
# %%
df_final.loc[
        (df_final['Ingressos'].notna())|
        (df_final['PISTA  PREMIUM'].notna())|
        (df_final['Cad. Inferior'].notna())|
        (df_final['Pacotes'].notna()),'Status'
        ] = 'Aberto'
# %%
df_final.to_excel('teste.xlsx')
# %%
df_final.tail(60)
# %%
