from customtkinter import *

class ConnectWindow(CTk):
    def __init__(self):
        super().__init__()

        self.name = "Player"
        self.host = "192.168.0.152" 
        self.port = 8081
        self.connected = False  

        self.title('Agario Launcher')
        self.geometry('300x400')

        CTkLabel(self, text='Вхід у гру', font=('Arial', 20, 'bold')).pack(pady=20)

        self.name_entry = CTkEntry(self, placeholder_text='Нікнейм')
        self.name_entry.pack(pady=10, padx=20, fill='x')

        self.host_entry = CTkEntry(self, placeholder_text='IP (напр. 192.168.0.152)')
        self.host_entry.insert(0, '127.0.0.1')
        self.host_entry.pack(pady=10, padx=20, fill='x')

        self.port_entry = CTkEntry(self, placeholder_text='Порт (напр. 8081)')
        self.port_entry.insert(0, '8081')
        self.port_entry.pack(pady=10, padx=20, fill='x')

        CTkButton(self, text='ПРИЄДНАТИСЯ', command=self.on_connect, height=40).pack(pady=20, padx=20, fill='x')

    def on_connect(self):
        if self.name_entry.get():
            self.name = self.name_entry.get()
        if self.host_entry.get():
            self.host = self.host_entry.get()
        try:
            self.port = int(self.port_entry.get())
            self.connected = True
            self.destroy()
        except ValueError:
            pass