from tkinter import filedialog
from pypdf import PdfWriter,PdfReader
import customtkinter as ctk
from fpdf import FPDF
import os
import sqlite3
from datetime import datetime
from CTkTable import CTkTable
from watchdog.observers import Observer
from watchdog.events import PatternMatchingEventHandler, DirCreatedEvent, FileCreatedEvent, DirMovedEvent, \
    FileMovedEvent
import time
import json

con=sqlite3.connect('testi_ngpdf.db')
c=con.cursor()

c.execute("""CREATE TABLE IF NOT EXISTS pdf_database(date,name text,size text )""")

pdf_app=ctk.CTk()
pdf_app.title("PDF Manager")
pdf_app.geometry("800x600")
pdf_app.resizable(False,True)
ctk.set_appearance_mode("light")


folders_to_check=["C:/Users/Rukshan/Desktop","C:/Users/Rukshan/Downloads","C:/Users/Rukshan/Documents"]
for folders in folders_to_check:
    for root_dir, dirs, files in os.walk(folders):
        for file in files:
            if file.endswith(".pdf"):
                full_path=os.path.join(root_dir,file)
                size=os.path.getsize(full_path) // 1024
                date=datetime.fromtimestamp(os.path.getmtime(full_path)).strftime("%Y-%m-%d")
                name=file
                c.execute("SELECT * FROM pdf_database WHERE name=?", (name,))
                checking_data = c.fetchone()
                if checking_data is not None:
                    pass
                else:
                    c.execute("INSERT INTO pdf_database(date,name,size) VALUES(?,?,?)", (date,name,f"{size} KB"))
                    con.commit()


pdf = ctk.CTkLabel(pdf_app, text="Current pdfs")
pdf.place(x=190, y=20)
c.execute("SELECT * FROM pdf_database")
pdf_data = c.fetchall()

pdf_table_data = [["Created Date","Name", "Size"]] + pdf_data
try:
    with open("theme_for_pdf_app.json", "r") as f:
        a= json.load(f)["theme"]
except:
    a ="dark"
if a=="light":
    pdf_summery_table = CTkTable(master=pdf_app, values=pdf_table_data, colors=["#FFFFFF", "#FFFFFF"],
                          header_color="#2A8CFF", corner_radius=10)
    pdf_summery_table.place(x=210, y=50)

elif a=="dark":
    pdf_summery_table = CTkTable(master=pdf_app, values=pdf_table_data, colors=["#1E1E1E", "#1E1E1E"],
                                 header_color="#2A8CFF", corner_radius=10)
    pdf_summery_table.place(x=210, y=50)

def refresh():
    global pdf_summery_table
    pdf_summery_table.destroy()
    c.execute("SELECT * FROM pdf_database")
    pdf_data = c.fetchall()
    pdf_table_data = [["Created Date", "Name", "Size"]] + pdf_data
    try:
        with open("theme_for_pdf_app.json", "r") as f:
            a = json.load(f)["theme"]
    except:
        a = "dark"
    if a == "light":
        pdf_summery_table = CTkTable(master=pdf_app, values=pdf_table_data, colors=["#FFFFFF", "#FFFFFF"],
                                     header_color="#2A8CFF", corner_radius=10)
        pdf_summery_table.place(x=210, y=50)

    elif a == "dark":
        pdf_summery_table = CTkTable(master=pdf_app, values=pdf_table_data, colors=["#1E1E1E", "#1E1E1E"],
                                     header_color="#2A8CFF", corner_radius=10)
        pdf_summery_table.place(x=210, y=50)

def merge():
    name=ctk.CTkInputDialog(text="The name of the pdf you want to create:")
    n=name.get_input()
    path=filedialog.askopenfilenames(initialdir="C:/Users/Rukshan/Desktop/Documents",title="Select your pdf",filetypes=[("PDF files","*.pdf")])
    writer=PdfWriter()
    for i in path:
        writer.append(i)
    writer.write(f"{n}.pdf")
    writer.close()

def extract():
    path = filedialog.askopenfilename(initialdir="C:/Users/Rukshan/Desktop/Documents", title="Select your pdf",filetypes=[("PDF files", "*.pdf")])
    reader=PdfReader(path)

    text_window=ctk.CTkToplevel(pdf_app)
    text_window.title("PDF Manager")
    text_window.geometry("800x600")
    text_window.resizable(False, True)
    textbox = ctk.CTkTextbox(text_window, width=500, height=400)
    textbox.pack()

    for x in range(len(reader.pages)):
        page=reader.pages[x]
        a=page.extract_text()
        textbox.insert("0.0",a)

    all_text=textbox.get("0.0","end")
    text_window.clipboard_append(all_text)

def split():
    path = filedialog.askopenfilename(initialdir="C:/Users/Rukshan/Desktop/Documents", title="Select your pdf",filetypes=[("PDF files", "*.pdf")])
    reader = PdfReader(path)
    count=len(reader.pages)

    for i in range(count):
        writer = PdfWriter()
        writer.add_page(reader.pages[i])

        with open(f"part{i}.pdf","wb")as f:
            writer.write(f)

def create_pdf():
    text_window = ctk.CTkToplevel(pdf_app)
    text_window.title("PDF Manager")
    text_window.geometry("800x600")
    text_window.resizable(False, True)
    textbox = ctk.CTkTextbox(text_window, width=500, height=400)
    textbox.pack()

    pdf = FPDF('p', 'mm', 'Letter')
    pdf.add_page()
    def add_image():
        path = filedialog.askopenfilename(initialdir="C:/Users/", title="Select your Image",filetypes=[("Images", "*.jpg *.jpeg *.png *.gif")])
        if path:
            pdf.image(path,x=10,y=60,w=100)

    def done():
        text = textbox.get("0.0", "end")
        pdf.set_xy(20, 25)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font('helvetica', '', 10)
        pdf.multi_cell(40, 10, text)

        pdf.output("create.pdf")
        text_window.destroy()

    image_button = ctk.CTkButton(text_window, text="Add Images", command=add_image)
    image_button.place(x=10, y=100)
    done_button = ctk.CTkButton(text_window, text="Done", command=done)
    done_button.place(x=10, y=10)

merge_button=ctk.CTkButton(pdf_app,text="Merge",command=merge)
merge_button.place(x=10,y=10)
extract_button=ctk.CTkButton(pdf_app,text="Extract texts",command=extract)
extract_button.place(x=10,y=50)
split_button=ctk.CTkButton(pdf_app,text="Split",command=split)
split_button.place(x=10,y=100)
create_button=ctk.CTkButton(pdf_app,text="Create",command=create_pdf)
create_button.place(x=10,y=150)


separator=ctk.CTkFrame(pdf_app,width=2,height=250,fg_color="gray")
separator.pack(side="left",fill="y",padx=170)


class Handler(PatternMatchingEventHandler):
    def __init__(self):
        super().__init__(patterns=["*.pdf"],ignore_directories=True,case_sensitive=False)

    def on_deleted(self, event):
        if event.src_path.lower().endswith('.pdf'):
            file_name=os.path.basename(event.src_path)

            con2 = sqlite3.connect('testi_ngpdf.db')
            c2 = con2.cursor()
            c2.execute("DELETE FROM pdf_database WHERE name=?",(file_name,))
            con2.commit()
            con2.close()
            pdf_app.after(0,refresh)

    def on_moved(self, event):
        if event.dest_path.lower().endswith('.pdf'):
            name=os.path.basename(event.dest_path)
            size = os.path.getsize(event.dest_path) // 1024
            date = datetime.fromtimestamp(os.path.getmtime(event.dest_path)).strftime("%Y-%m-%d")

            con3 = sqlite3.connect('testi_ngpdf.db')
            c3 = con3.cursor()
            c3.execute("INSERT INTO pdf_database(date,name,size) VALUES(?,?,?)", (date,name,f"{size} KB"))
            con3.commit()
            con3.close()
            pdf_app.after(0, refresh)

    def on_created(self, event):
        if event.src_path.lower().endswith('.pdf'):
            name = os.path.basename(event.src_path)
            size = os.path.getsize(event.src_path) // 1024
            date = datetime.fromtimestamp(os.path.getmtime(event.src_path)).strftime("%Y-%m-%d")

            con4 = sqlite3.connect('testi_ngpdf.db')
            c4 = con4.cursor()
            c4.execute("INSERT INTO pdf_database(date,name,size) VALUES(?,?,?)", (date,name,f"{size} KB"))
            con4.commit()
            con4.close()
            pdf_app.after(0, refresh)


def choose(value):
    if value=="dark":
        ctk.set_appearance_mode("dark")
    elif value=="light":
        ctk.set_appearance_mode("light")
    with open("theme_for_pdf_app.json","w")as f:
        json.dump({"theme":value},f)
    refresh()

themes=["dark","light"]

def load_theme():
    try:
        with open("theme_for_pdf_app.json","r")as f:
            return json.load(f)["theme"]
    except:
        return "dark"

current_theme=load_theme()
ctk.set_appearance_mode(current_theme)

combo=ctk.CTkComboBox(pdf_app,values=themes,command=choose)
combo.place(x=10,y=300)
value=combo.get()

maxi_for_pdf=Observer()
for path_for_checks in folders_to_check:
    maxi_for_pdf.schedule(Handler(),path=path_for_checks,recursive=True)
maxi_for_pdf.start()
pdf_app.mainloop()
maxi_for_pdf.stop()

maxi_for_pdf.join()
