import tkinter as tk
from tkinter import filedialog, messagebox
from consolidar import consolidar

janela = tk.Tk()
janela.title('tkinter_teste')
janela.geometry('900x800+100+100')

tk.Label(janela, text='Digite o nome do evento como na tabela Relatorios_premium:').pack()
campo_nome = tk.Entry(janela, width=50)
campo_nome.pack()

tk.Label(janela, text='Digite a data do evento  AAAA-MM-DD:').pack()
campo_data = tk.Entry(janela, width=50)
campo_data.pack()

tk.Label(janela, text='Digite o ID do evento:').pack()
campo_id = tk.Entry(janela, width=50)
campo_id.pack()

tk.Label(janela, text='escolha a etiqueteira :').pack()
lista = tk.Listbox(janela, width=50, height=3,exportselection=False)
lista.insert(tk.END, 'eventim')
lista.insert(tk.END, 'ticketmaster')
lista.insert(tk.END, 'outros')
lista.pack()

lista_camarote=[]

def anexar():
    caminho = filedialog.askopenfilename(title="Escolha o arquivo")
    lista_camarote.append(caminho)

tk.Button(janela, text="Anexar arquivo", command=anexar).pack(pady=10)

def finalizar():
    campo_nome.delete(0,tk.END)
    campo_data.delete(0,tk.END)
    lista.delete(0,tk.END)
    campo_id.delete(0,tk.END)
    lista_camarote.clear()

def fechar():
    janela.destroy()

def finalizar_fechar():
    finalizar()
    fechar()

def enviar():
    nome = campo_nome.get()
    data = campo_data.get()
    ticket = lista.get(lista.curselection())
    ID = campo_id.get()
    caminho = lista_camarote[-1]

    print(f"""Nome do arquivo: {nome}\nData do evento: {data} \nID do evento: {ID} \nCaminho do arquivo: {caminho} \nTicketeira: {ticket}""")

    info = tk.Toplevel(janela)
    info.title("Informações enviadas")
    info.geometry("800x250")
    tk.Label(info, text=f'Nome do arquivo: {nome}').pack()
    tk.Label(info, text=f'Data do evento: {data}').pack()
    tk.Label(info, text=f'ID do evento: {ID}').pack()
    tk.Label(info, text=f'Caminho do arquivo: {caminho}').pack()
    tk.Label(info, text=f'Ticketeira: {ticket}').pack()
    tk.Button(info, text="OK", command=finalizar_fechar).pack(pady=10)

    consolidar(nome,caminho,data,ticket,ID)
    return 

tk.Button(janela, text='Confirmar',command=enviar).pack(pady=20)

janela.mainloop()