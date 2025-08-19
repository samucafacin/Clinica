import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from datetime import datetime

# ---------------- Superclasse ----------------
class Pessoa:
    def __init__(self, nome: str, cpf: str, data_nascimento: str):
        self.nome = nome
        self.cpf = cpf
        self.data_nascimento = data_nascimento

    def exibir_dados(self):
        return f"Nome: {self.nome} | CPF: {self.cpf} | Nascimento: {self.data_nascimento}"


# ---------------- Paciente ----------------
class Paciente(Pessoa):
    def __init__(self, nome: str, cpf: str, data_nascimento: str):
        super().__init__(nome, cpf, data_nascimento)
        self.historico_medico = []
        self.consultas = []

    def adicionar_historico(self, info: str):
        self.historico_medico.append(info)

    def agendar_consulta(self, consulta):
        self.consultas.append(consulta)

    def listar_consultas(self):
        return [str(c) for c in self.consultas]


# ---------------- Médico ----------------
class Medico(Pessoa):
    def __init__(self, nome: str, cpf: str, data_nascimento: str, especialidade: str, crm: str):
        super().__init__(nome, cpf, data_nascimento)
        self.especialidade = especialidade
        self.crm = crm
        self.agenda = []

    def ver_agenda(self):
        return [str(c) for c in self.agenda]

    def atender_consulta(self, consulta, observacao: str):
        consulta.concluir(observacao)
        consulta.paciente.adicionar_historico(observacao)


# ---------------- Consulta ----------------
class Consulta:
    def __init__(self, data_hora: datetime, paciente: Paciente, medico: Medico):
        self.data_hora = data_hora
        self.paciente = paciente
        self.medico = medico
        self.status = "Agendada"
        self.observacoes = ""

    def marcar(self):
        self.status = "Agendada"

    def concluir(self, obs: str):
        self.status = "Concluída"
        self.observacoes = obs

    def cancelar(self):
        self.status = "Cancelada"

    def __str__(self):
        return f"{self.data_hora.strftime('%d/%m/%Y %H:%M')} | {self.paciente.nome} x {self.medico.nome} | Status: {self.status}"


# ---------------- Clínica ----------------
class Clinica:
    def __init__(self):
        self.pacientes = []
        self.medicos = []
        self.consultas = []

    def adicionar_paciente(self, paciente: Paciente):
        self.pacientes.append(paciente)

    def adicionar_medico(self, medico: Medico):
        self.medicos.append(medico)

    def agendar_consulta(self, paciente: Paciente, medico: Medico, data_hora: datetime):
        consulta = Consulta(data_hora, paciente, medico)
        paciente.agendar_consulta(consulta)
        medico.agenda.append(consulta)
        self.consultas.append(consulta)
        return consulta

    def listar_consultas_por_medico(self, medico: Medico):
        return [str(c) for c in self.consultas if c.medico == medico]

    def listar_consultas_por_paciente(self, paciente: Paciente):
        return [str(c) for c in self.consultas if c.paciente == paciente]


# ---------------- Interface Tkinter ----------------
clinica = Clinica()

root = tk.Tk()
root.title("🏥 Sistema de Clínica Médica")
root.geometry("800x800")
root.configure(bg="#f0f4f7")

# --------- Tema do ttk ---------
style = ttk.Style()
style.theme_use("clam")

style.configure("TButton",
                font=("Segoe UI", 10, "bold"),
                padding=6,
                relief="flat",
                background="#1976D2",
                foreground="white")
style.map("TButton",
          background=[("active", "#1565C0")])

style.configure("TLabel",
                font=("Segoe UI", 10),
                background="#f0f4f7")

style.configure("TLabelframe.Label",
                font=("Segoe UI", 11, "bold"),
                foreground="#0D47A1")

# --------- Container com Scroll ---------
container = ttk.Frame(root)
container.pack(fill="both", expand=True)

canvas = tk.Canvas(container, bg="#f0f4f7")
canvas.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
scrollbar.pack(side="right", fill="y")

canvas.configure(yscrollcommand=scrollbar.set)
canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

conteudo = ttk.Frame(canvas)
canvas.create_window((0, 0), window=conteudo, anchor="nw")

# Rolagem pelo mouse
def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

canvas.bind_all("<MouseWheel>", on_mousewheel)   


# ---------------- Funções ----------------
def cadastrar_paciente():
    nome, cpf, nasc = entrada_nome_p.get(), entrada_cpf_p.get(), entrada_nasc_p.get()
    if nome and cpf and nasc:
        p = Paciente(nome, cpf, nasc)
        clinica.adicionar_paciente(p)
        messagebox.showinfo("✅ Sucesso", f"Paciente {nome} cadastrado!")
        entrada_nome_p.delete(0, tk.END)
        entrada_cpf_p.delete(0, tk.END)
        entrada_nasc_p.delete(0, tk.END)
    else:
        messagebox.showwarning("⚠ Atenção", "Preencha todos os campos!")


def cadastrar_medico():
    nome, cpf, nasc, esp, crm = (
        entrada_nome_m.get(),
        entrada_cpf_m.get(),
        entrada_nasc_m.get(),
        entrada_esp_m.get(),
        entrada_crm_m.get(),
    )
    if nome and cpf and nasc and esp and crm:
        m = Medico(nome, cpf, nasc, esp, crm)
        clinica.adicionar_medico(m)
        messagebox.showinfo("✅ Sucesso", f"Médico {nome} cadastrado!")
        entrada_nome_m.delete(0, tk.END)
        entrada_cpf_m.delete(0, tk.END)
        entrada_nasc_m.delete(0, tk.END)
        entrada_esp_m.delete(0, tk.END)
        entrada_crm_m.delete(0, tk.END)
    else:
        messagebox.showwarning("⚠ Atenção", "Preencha todos os campos!")


def agendar_consulta():
    nome_p, nome_m = entrada_cons_p.get(), entrada_cons_m.get()
    dt_str, hr_str = entrada_cons_data.get(), entrada_cons_hora.get()

    paciente = next((p for p in clinica.pacientes if p.nome == nome_p), None)
    medico = next((m for m in clinica.medicos if m.nome == nome_m), None)

    try:
        dt = datetime.strptime(f"{dt_str} {hr_str}", "%d-%m-%Y %H:%M")
    except ValueError:
        messagebox.showerror("❌ Erro", "Data/hora inválida! Use DD-MM-AAAA e HH:MM.")
        return

    if paciente and medico:
        consulta = clinica.agendar_consulta(paciente, medico, dt)
        messagebox.showinfo("✅ Sucesso", f"Consulta agendada:\n{consulta}")
        atualizar_listagem()
    else:
        messagebox.showwarning(" Atenção", "Paciente ou Médico não encontrado!")


def atualizar_listagem():
    listbox_consultas.delete(0, tk.END)
    for c in clinica.consultas:
        listbox_consultas.insert(tk.END, str(c))


def atender_selecionada():
    sel = listbox_consultas.curselection()
    if not sel:
        messagebox.showwarning(" Atenção", "Selecione uma consulta!")
        return

    idx = sel[0]
    consulta = clinica.consultas[idx]

    obs = simpledialog.askstring("Atender Consulta", f"Observação para {consulta.paciente.nome}:")
    if obs:
        consulta.medico.atender_consulta(consulta, obs)
        atualizar_listagem()
        messagebox.showinfo("✅ Sucesso", "Consulta concluída!")


# ---------------- Frames ----------------
frame_paciente = ttk.LabelFrame(conteudo, text="Cadastro de Paciente", padding=10)
frame_paciente.pack(fill="both", expand=True, padx=80, pady=8)

frame_medico = ttk.LabelFrame(conteudo, text="Cadastro de Médico", padding=10)
frame_medico.pack(fill="both", expand=True, padx=80, pady=8)

frame_consulta = ttk.LabelFrame(conteudo, text="Agendar Consulta", padding=10)
frame_consulta.pack(fill="both", expand=True, padx=80, pady=8)

frame_listagem = ttk.LabelFrame(conteudo, text="Listagem / Atender Consultas", padding=10)
frame_listagem.pack(fill="both", expand=True, padx=80, pady=8)



# ---------------- Cadastro Paciente ----------------
ttk.Label(frame_paciente, text="Nome:").grid(row=0, column=0, sticky="e", pady=2)
entrada_nome_p = ttk.Entry(frame_paciente, width=30)
entrada_nome_p.grid(row=0, column=1, pady=2)

ttk.Label(frame_paciente, text="CPF:").grid(row=1, column=0, sticky="e", pady=2)
entrada_cpf_p = ttk.Entry(frame_paciente, width=30)
entrada_cpf_p.grid(row=1, column=1, pady=2)

ttk.Label(frame_paciente, text="Data Nasc (DD-MM-AAAA):").grid(row=2, column=0, sticky="e", pady=2)
entrada_nasc_p = ttk.Entry(frame_paciente, width=30)
entrada_nasc_p.grid(row=2, column=1, pady=2)

ttk.Button(frame_paciente, text="Cadastrar Paciente", command=cadastrar_paciente).grid(row=3, column=1, columnspan=2, pady=8)


# ---------------- Cadastro Médico ----------------
ttk.Label(frame_medico, text="Nome:").grid(row=0, column=0, sticky="e", pady=2)
entrada_nome_m = ttk.Entry(frame_medico, width=30)
entrada_nome_m.grid(row=0, column=1, pady=2)

ttk.Label(frame_medico, text="CPF:").grid(row=1, column=0, sticky="e", pady=2)
entrada_cpf_m = ttk.Entry(frame_medico, width=30)
entrada_cpf_m.grid(row=1, column=1, pady=2)

ttk.Label(frame_medico, text="Data Nasc (DD-MM-AAAA):").grid(row=2, column=0, sticky="e", pady=2)
entrada_nasc_m = ttk.Entry(frame_medico, width=30)
entrada_nasc_m.grid(row=2, column=1, pady=2)

ttk.Label(frame_medico, text="Especialidade:").grid(row=3, column=0, sticky="e", pady=2)
entrada_esp_m = ttk.Entry(frame_medico, width=30)
entrada_esp_m.grid(row=3, column=1, pady=2)

ttk.Label(frame_medico, text="CRM:").grid(row=4, column=0, sticky="e", pady=2)
entrada_crm_m = ttk.Entry(frame_medico, width=30)
entrada_crm_m.grid(row=4, column=1, pady=2)

ttk.Button(frame_medico, text="Cadastrar Médico", command=cadastrar_medico).grid(row=5, column=1, columnspan=2, pady=8)


# ---------------- Agendar Consulta ----------------
ttk.Label(frame_consulta, text="Paciente (nome):").grid(row=0, column=0, sticky="e", pady=2)
entrada_cons_p = ttk.Entry(frame_consulta, width=30)
entrada_cons_p.grid(row=0, column=1, pady=2)

ttk.Label(frame_consulta, text="Médico (nome):").grid(row=1, column=0, sticky="e", pady=2)
entrada_cons_m = ttk.Entry(frame_consulta, width=30)
entrada_cons_m.grid(row=1, column=1, pady=2)

ttk.Label(frame_consulta, text="Data (DD-MM-AAAA):").grid(row=2, column=0, sticky="e", pady=2)
entrada_cons_data = ttk.Entry(frame_consulta, width=30)
entrada_cons_data.grid(row=2, column=1, pady=2)

ttk.Label(frame_consulta, text="Hora (HH:MM):").grid(row=3, column=0, sticky="e", pady=2)
entrada_cons_hora = ttk.Entry(frame_consulta, width=30)
entrada_cons_hora.grid(row=3, column=1, pady=2)

ttk.Button(frame_consulta, text="Agendar Consulta", command=agendar_consulta).grid(row=4, column=1, columnspan=2, pady=8)


# ---------------- Listagem / Atender ----------------
listbox_consultas = tk.Listbox(frame_listagem, width=95, height=10, font=("Consolas", 10))
listbox_consultas.grid(row=0, column=0, columnspan=2, pady=5)

ttk.Button(frame_listagem, text="Atualizar Listagem", command=atualizar_listagem).grid(row=1, column=0, pady=8)
ttk.Button(frame_listagem, text="Atender Consulta Selecionada", command=atender_selecionada).grid(row=1, column=1, pady=8)


# Iniciar listagem
atualizar_listagem()
root.mainloop()
