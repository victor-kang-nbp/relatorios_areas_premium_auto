# Relatorios ares premium auto

## capacidade.py 
Puxa o df do excel de modelo no share point usando a API do sharepoint (o codigo de conecção esta no sharepoint.py)
- Função excel_modelo pega o df retira as coluna de Ingresso ; PISTA PREMIUM ; Cad. Inferior ; Pacotes ; Tipo Pacote e envia o restante para ser usado na consolidação 
- Função nome_evento extrai do df o nome do evento do geito que esta escrito .... escrito porem descontinuado 
- Função data_evento extrai do df a data do evento ..... descontinuado 
- Função capacidades extrai do df o numero do camarote e a capacidede maxima dele e envia um dicionario com chave numero do camarote e valor capacidede para ser usada na conta de separa as os camarotes unificados 

## etl_eventim.py
Faz o etl da planilha da eventim exclui colunas desnecessarias ; separa camarotes unificados ; padroniza as nomenclaturas dos camarotes 
- Função etl_event recebe o caminho da planilhas que vem do eventim em formato de CSV reliza todo o etl e devolve um df com coluna Número ; Ingresso ; PISTA PREMIUM ; Cad. Inferior

## etl_ticketmaster.py 
Realiza a etl da planilha do ticketmaster exclui colunas desnecessarias ; padroniza as nomenclaturas ;  imputa os valores do df lido para um novo df com as colunas certas 
- Função etl_master recebe o caminho da planilha recebida pela ticketmaster em formato xlsx (excel) e devolve um df com coluna Número ; Ingresso ; PISTA PREMIUM ; Cad. Inferior

## etl_pipedrive.py
Faz a etl da tabela PIPEDRIVE_FATO_OPERACIONA extraida do banco de dados SQLserver usando SQLalquemy e ODBC Driver 18 for SQL Server (baixado por fora do python)
- Função etl_pipe recebe a data do evento realiza a conexão com o banco de dados e usa a data como filtro na querry devolve um df com colunas Número ; Pacotes ; Tipo Pacote

## consolidar.py 
Consolida todos os df em um, ajusta os tipos de valor de coluna, troca os zeros por NA, imputa os nomes ids e datas coretos salva ele como excel na mesma pasta do codigo 
Função consolidar recebe: 
- nome - nome do evento como esta ecrito na planilha modelo Relatorios_Premium 
- caminho - caminho ate o arquivo da tiqueteira 
- data - data do evento escrito de forma padão AAAA-MM-DD
- qual_ticketeira - nome da tiqueteira do evento
- id - codigo interno do evento em espcifico nnnn_nnnn
Salva a planilha na mesma pasta do codigo com o nome relatorios_premium_pre

## tkinter_tste.py
Cria uma anela para o usuario imputar os dados nesessarios para rodar o codigo 
A janela abre pedindo:
- Nome do evento como esta ecrito na planilha modelo Relatorios_Premium 
- Botao que abre o navegador de arquivos de windows para selecionar o caminho ate o arquivo da tiqueteira 
- Data do evento escrito de forma padão AAAA-MM-DD
- Dando 3 opçoes para ecolher o nome da tiqueteira do evento
- Codigo interno do evento em espcifico nnnn_nnnn
- Botão de enviar confirma os imputs chama a função de consolidar e abre outra janela info mostrando os imputs 
A janela info mostra os imputs confirmados e um botão ok que limpa as variaveis dos imputs e fecha as janelas 

## sharepoint.py 
Script que faz a conexão com o share point para puxar a planilha relatorios_premuim 
- Função sharepoint_header cria o header da API request apartir das credenciais do config.env
- Função sharepoint_link recebe o link do arquivo no sharepoint e criptografa ele do jeto que a API recebe 
- Função sharepoint_request realiza o API request usando o link encodado e o header feito e tranforma em df com o nome da aba no excel 

## depara.py 
Arquivo com funções para puxar um dicionario para padronizar as nomenclaturas dos camarotes 
- Função de_para_evetim dicionario para padronizar nomenclaturas de camarotes
- Função de_para_master dicionario para padronizar nomenclaturas de camarotes
- Função de_para_pipedrive dicionario para padronizar nomenclaturas de camarotes
