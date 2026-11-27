import tkinter as tk
from tkinter import filedialog, messagebox

janela = tk.Tk()
janela.title('tkinter_teste')
janela.geometry('900x800+100+100')

tk.Label(janela, text='Digite o nome do evento como na tabela Relatorios_premium:').pack()
campo_nome = tk.Entry(janela, width=50)
campo_nome.pack()

tk.Label(janela, text='Digite a data do evento  DD/MM/AAAA:').pack()
campo_data = tk.Entry(janela, width=50)
campo_data.pack()

tk.Label(janela, text='Digite o ID do evento:').pack()
campo_id = tk.Entry(janela, width=50)
campo_id.pack()

tk.Label(janela, text='escolha a etiqueteira :').pack()
lista = tk.Listbox(janela, width=50, height=3)
lista.insert(tk.END, 'eventim')
lista.insert(tk.END, 'ticketmaster')
lista.insert(tk.END, 'outros')
lista.pack()

lista_camarote=[]

def anexar():
    caminho = filedialog.askopenfilename(title="Escolha o arquivo")
    lista_camarote.append(caminho)

tk.Button(janela, text="Anexar arquivo", command=anexar).pack(pady=10)

def enviar():
    nome = campo_nome.get()
    data = campo_data.get()
    ticket = lista.get(0)
    ID = campo_id.get()
    caminho = lista_camarote[-1]

    print(nome , data , ID , caminho,ticket)
    return 

tk.Button(janela, text='Confirmar',command=enviar).pack(pady=20)

janela.mainloop()