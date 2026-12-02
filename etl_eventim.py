# %%
import pandas as pd 
import re
from pathlib import Path 
from capacidades import capacidades , nome_evento
from depara import de_para_eventim
#%%
def etl_event(caminho):
    #  LE O CSV QUE TEM O MESMO NOME QUE NA TABELA RELATORIO_PREMIUM ({MODELO})

    path_eventim = Path(caminho)

    eventim = pd.read_csv(path_eventim,
                        sep=";",
                        skiprows=2)

    # EXCLUI AS COLUNAS INUTEIS 
    COLUNAS_DESNECESSARIAS = ['N° solicitação', 
                            'Ingresso', 
                            'Cessionário', 
                            'Pagamento', 
                            'Valor Unt. do Ingresso - PISTA PREMIUM - INTEIRA (Ativo)', 
                            'Valor Unt. do Ingresso - PISTA PREMIUM - MEIA (Ativo)',
                            'Valor Unt. do Ingresso - CADEIRA INFERIOR - INTEIRA (Ativo)',
                            'Valor Unt. do Ingresso - CADEIRA INFERIOR - MEIA (Ativo)',
                            'Valor Unt. do Ingresso - CAMAROTE COM VISÃO - PREÇO ÚNICO (Ativo)',
                            'Quantidade Total',
                            'Total']

    eventim_df = eventim.drop(columns=COLUNAS_DESNECESSARIAS)

    # EXCLUI AS LINHAS DE STATUS QUE ESTAO COMO CANCELADO 
    eventim_df_semcancelados = eventim_df[eventim_df['Status']!='Cancelado']

    # SOMA AS COLUNAS PISTA PREMIUM E CADEIRA INFERIOR E COLOCA EM OUTRA COLUNA COM O MESMO NOME DA PLAN DESTINO
    PARES_DE_COLUNAS = [
        ['PISTA  PREMIUM ','PISTA PREMIUM - INTEIRA (Ativo)','PISTA PREMIUM - MEIA (Ativo)'],
        ['Cad. Inferior ','CADEIRA INFERIOR - INTEIRA (Ativo)','CADEIRA INFERIOR - MEIA (Ativo)']
    ]

    eventim_colunas_consolidadas = eventim_df_semcancelados.copy()

    for i in PARES_DE_COLUNAS:
        eventim_colunas_consolidadas[i[0]] = eventim_colunas_consolidadas[i[1:]].sum(axis=1)

    # EXCLUI AS COLUNAS JA SOAMDAS E RENOMEIA A DE CAMAROTES PARA INGRESSOS 
    COLUNAS_DROP = ['PISTA PREMIUM - INTEIRA (Ativo)',
                    'PISTA PREMIUM - MEIA (Ativo)',
                    'CADEIRA INFERIOR - INTEIRA (Ativo)',
                    'CADEIRA INFERIOR - MEIA (Ativo)',
                    'Status']

    eventim_elim_colunas = eventim_colunas_consolidadas.rename(columns={'CAMAROTE COM VISÃO - PREÇO ÚNICO (Ativo)':
                                                                        'Ingressos'})

    eventim_elim_colunas = eventim_elim_colunas.drop(columns=COLUNAS_DROP)

    # EXCLUI AS LINHAS QUE TEM CAMAROTES TESTE 
    eventim_sem_teste = eventim_elim_colunas[eventim_elim_colunas['Camarote']!='camarote teste']
    eventim_sem_teste = eventim_sem_teste[eventim_sem_teste['Camarote']!='azp teste']
    # IMPORTA OS DICIONARIOS DE CAPACIDAES E DEPARA
    limites = capacidades()
    depara = de_para_eventim()

    # SEPARA OS CAMAROTES AGRUPADOS COMO 366 A 368; 314 E 315; DOS RESTAURANTES BRAZA E LACOPPA 
    novas_linhas = []
    linhas_velhas = []
    padrao_e_num = re.compile(r'(?<=\d) e (?=\d)')
    padrao_e_let = re.compile(r'[^\W\d_] e [^\W\d_]')

    for index , linhas in eventim_sem_teste.iterrows():
        camarote = linhas['Camarote']
        quantidade_ingressos = linhas['Ingressos']
        quantidade_PISTA = linhas['PISTA  PREMIUM ']
        quantidade_Cad = linhas['Cad. Inferior ']
        if (' a ' in camarote) :
            linhas_velhas.append(camarote)
            numeros = camarote.split(' a ')
            for i in range(int(numeros[0]),int(numeros[1])+1):
                if quantidade_ingressos <= 0 and quantidade_Cad <= 0 and quantidade_PISTA <= 0:
                    break
                alocacao_ingressos = min(quantidade_ingressos,limites[i])
                alocacao_PISTA = min(quantidade_PISTA,limites[i])
                alocacao_Cad = min(quantidade_Cad,limites[i])

                novas_linhas.append({'Camarote':str(i),
                                    'Ingressos':alocacao_ingressos,
                                    'PISTA  PREMIUM ':alocacao_PISTA,
                                    'Cad. Inferior ':alocacao_Cad })
                
                quantidade_ingressos -= alocacao_ingressos
                quantidade_PISTA -= alocacao_PISTA
                quantidade_Cad -= alocacao_Cad

        if (padrao_e_num.search(camarote)):
            linhas_velhas.append(camarote)
            numeros = camarote.split(' e ')
            for i in range(int(numeros[0]),int(numeros[1])+1):
                if quantidade_ingressos <= 0 and quantidade_Cad <= 0 and quantidade_PISTA <= 0:
                    break
                alocacao_ingressos = min(quantidade_ingressos,limites[i])
                alocacao_PISTA = min(quantidade_PISTA,limites[i])
                alocacao_Cad = min(quantidade_Cad,limites[i])
        
                novas_linhas.append({'Camarote':str(i),
                                    'Ingressos':alocacao_ingressos,
                                    'PISTA  PREMIUM ':alocacao_PISTA,
                                    'Cad. Inferior ':alocacao_Cad })
                        
                quantidade_ingressos -= alocacao_ingressos
                quantidade_PISTA -= alocacao_PISTA
                quantidade_Cad -= alocacao_Cad

        if padrao_e_let.search(camarote):
            linhas_velhas.append(camarote)
            restaurantes = camarote.split(' e ')
            restaurantes = restaurantes[::-1]
            for j in restaurantes:
                j = depara[j]
                alocacao_ingressos = min(quantidade_ingressos,limites[j])
                alocacao_PISTA = min(quantidade_PISTA,limites[j])
                alocacao_Cad = min(quantidade_Cad,limites[j])

                novas_linhas.append({'Camarote':j,
                                    'Ingressos':alocacao_ingressos,
                                    'PISTA  PREMIUM ':alocacao_PISTA,
                                    'Cad. Inferior ':alocacao_Cad })
                
                quantidade_ingressos -= alocacao_ingressos
                quantidade_PISTA -= alocacao_PISTA
                quantidade_Cad -= alocacao_Cad

        else:
            continue

    novas_linhas_df = pd.DataFrame(novas_linhas)

    eventim_sem_inter = pd.concat([eventim_sem_teste,novas_linhas_df],ignore_index=False)
    eventim_sem_inter = eventim_sem_inter[~eventim_sem_inter['Camarote'].isin(linhas_velhas)]

    # PADRONIZA TUDO PARA O ESTILO DO EXCEL FINAL 
    eventim_sem_inter['Camarote'] = eventim_sem_inter['Camarote'].replace(depara)

    # AGRUPA LINHAS QUE FALAM DO MESMO CAMAROTE 
    eventim_group_by = eventim_sem_inter.groupby('Camarote', as_index=False).sum(numeric_only=True)

    # ###EXCLUIR LINHAS QUE COMEÇÃO COM AZP PORQUE ELAS SÃO ERRO DO BANCO DA EVENTIM
    # ###eventim_final = eventim_group_by[~eventim_group_by['Camarote'].str.startswith('AZP ',na=False)]
    
    
    # RETIRA O AZP DA FRENTE DO NUMERO 
    eventim_group_by['Camarote'] = eventim_group_by['Camarote'].str.replace('AZP ','',case=False, regex=False)

    # RETIRA CAMAROTES QUE COMEÇÃO COM NUMERO 1 2 5 6 7 8 9  
    eventim_group_by = eventim_group_by[~eventim_group_by['Camarote'].str[0].isin(list('1256789'))]

    # ELIMINA CAMAROTES COM MENOS DE 3 ALGARISMOS 
    eventim_final = eventim_group_by.drop(eventim_group_by[eventim_group_by['Camarote'].str.len() < 3].index)

    # RENOMEAR COLUNA CAMAROTE POR NUMERO
    eventim_final = eventim_final.rename(columns={'Camarote':'Número'})

    # FUNÇÃO PARA REALIZAR A CONEXÃO 

    return eventim_final

# %%
#edinho = etl_event(r'Evento_ED_SHEERAN_30112026185520 (1).csv')
#edinho.head()
# %%
#edinho.head(60)
# %%
#edinho.tail(60)
# %%
#~edinho['Número'].str.len() < 3 
# %%
