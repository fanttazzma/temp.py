import tkinter as tk
from tkinter import messagebox
import serial
import time
import threading

#Configura el puerto y la velocidad de baudios para el Arduino
arduino_port = "COM8" #Cambia esto al puerto donde este tu Arduino
baud_rate = 9600
arduino = None #Variable para la conexion serial

#Funcion para conectar al Arduino y enviar el limite de temperatura
def conectar():
    global arduino
    try:
        arduino = serial.Serial(arduino_port, baud_rate)
        time.sleep(2) #espera para que se establezca la conexion
        lbConection.config(text="Estado: Conectado", fg= "green")
        messagebox.showinfo("Conexion", "Conexion establecida")
        start_reading() #Inicia la lectura de datos en un hilo separado
    except serial.SerialException:
        messagebox.showerror("Error", "No se pudo conectar al Arduino. Verifique")

#Funcion para desconectar el Arduino
def desconectar():
    global arduino
    if arduino and arduino.is_open:
        arduino.close()
        lbConection.config(text="Estado: Desconectado", fg="red")
        messagebox.showinfo("Conexion", "Conexion Terminada")
    else: 
        messagebox.showwarning("Advertencia", "No hay conexion activa")

#Funcion para enviar el limite de temperatura al Arduino
def enviar_limite():
    global arduino
    if arduino and arduino.is_open:
        try:
            limite = tbLimTemp.get()
            if limite.isdigit(): #Verifica si el limite es un numero valido
                arduino.write(f"{limite}\n".encode()) #Envia el limite al Arduino
                messagebox.showinfo("Enviado", f"Limite de temperatura ({limite} grados C) enviado")
            else:
                messagebox.showerror("Error", "Ingrese un valor numero para el limite")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo enviar el limite: {e}")
    else:
        messagebox.showwarning("Advertencia", "Conectese al Arduino antes de enviar el limite")

#Funcion para leer datos desde el Arduino
def read_from_arduino():
    global arduino
    while arduino and arduino.is_open:
        try:
            data = arduino.readline().decode().strip() #Lee los datos de temperatura
            if "Temperatura" in data: #Filtra solo las lineas que contienen temperatura
                temp_value = data.split(":")[1].strip().split(" ")[0]
                lbTemp.config(text=f"{temp_value} grados C")
            time.sleep(1)
        except Exception as e:
            print (f"Error Leyendo Datos: {e}")
            break

#Funcion para inciiar la lectura en un hilo separado
def start_reading():
    thread = threading.Thread(target=read_from_arduino)
    thread.daemon = True
    thread.start()

#Configuracion de la interfaz grafica
root = tk.Tk()
root.title("Interfaz de Monitoreo de Temperatura")
root.geometry("300x350")

#Etiqueta de titulo de temperatura
lbTitleTemp = tk.Label(root, text="Temperatura Actual", font=("Arial", 12))
lbTitleTemp.pack(pady=10)

#Etiqueta para mostrar la temperatura
lbTemp = tk.Label(root, text="-- grados C", font=("Arial", 24))
lbTemp.pack()

#Etiqueta de estado de conexion
lbConection = tk.Label(root, text="Estado: Desconectado", fg="red", font=("Arial", 10))
lbConection.pack(pady=5)

#Entrada para el limite de temperatura
lbLimitTemp = tk.Label(root, text="Limite de temperatura:")
lbLimitTemp.pack(pady=5)
tbLimTemp = tk.Entry(root, width=10)
tbLimTemp.pack(pady=5)

#Boton para enviar el limite de temperatura
btnEnviar = tk.Button(root, text="Enviar Limite", command=enviar_limite, font=("Arial", 10))
btnEnviar.pack(pady=5)

#Boton de Conectar
btnConectar = tk.Button(root, text="Conectar", command=conectar, font=("Arial", 10))
btnConectar.pack(pady=5)

#Boton de Desconectar
btnDesconectar = tk.Button(root, text="Desconectar", command=desconectar, font=("Arial", 10))
btnDesconectar.pack(pady=5)

#Ejecuta la interfaz
root.mainloop()