import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


# ---------------------- DATABASE ----------------------

def get_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="katalog_filmow"
    )


def load_data():
    for row in tree.get_children():
        tree.delete(row)

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM Filmy")
    for film in c.fetchall():
        tree.insert("", tk.END, values=film)
    conn.close()


def add_film():
    t = entry_tytul.get()
    r = entry_rezyser.get()
    rok = entry_rok.get()
    oc = entry_ocena.get()

    if not t or not r:
        messagebox.showwarning("Błąd", "Tytuł i Reżyser są wymagane.")
        return

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO Filmy (tytul, rezyser, rok, ocena) VALUES (%s, %s, %s, %s)",
        (t, r, rok or None, oc or None)
    )
    conn.commit()
    conn.close()
    load_data()
    clear_form()


def delete_film():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Błąd", "Wybierz rekord.")
        return

    film_id = tree.item(selected)['values'][0]

    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM Filmy WHERE id = %s", (film_id,))
    conn.commit()
    conn.close()
    load_data()


def clear_form():
    entry_tytul.delete(0, tk.END)
    entry_rezyser.delete(0, tk.END)
    entry_rok.delete(0, tk.END)
    entry_ocena.delete(0, tk.END)


# ---------------------- EDIT WINDOW ----------------------

def open_edit_window(event):
    selected = tree.selection()
    if not selected:
        return

    film = tree.item(selected)["values"]
    film_id, tyt, rez, rok, oc = film

    win = tk.Toplevel(root)
    win.title("Edytuj Film")
    win.geometry("300x250")

    tk.Label(win, text="Tytuł").pack()
    e_t = tk.Entry(win); e_t.pack(); e_t.insert(0, tyt)

    tk.Label(win, text="Reżyser").pack()
    e_r = tk.Entry(win); e_r.pack(); e_r.insert(0, rez)

    tk.Label(win, text="Rok").pack()
    e_rok = tk.Entry(win); e_rok.pack(); e_rok.insert(0, rok)

    tk.Label(win, text="Ocena").pack()
    e_oc = tk.Entry(win); e_oc.pack(); e_oc.insert(0, oc)

    def save():
        conn = get_conn()
        c = conn.cursor()
        c.execute("""
            UPDATE Filmy SET tytul=%s, rezyser=%s, rok=%s, ocena=%s WHERE id=%s
        """, (e_t.get(), e_r.get(), e_rok.get(), e_oc.get(), film_id))
        conn.commit()
        conn.close()
        load_data()
        win.destroy()

    tk.Button(win, text="Zapisz", command=save).pack(pady=10)


# ---------------------- SEARCH ----------------------

def search():
    q = entry_szukaj.get()

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM Filmy WHERE tytul LIKE %s", (f"%{q}%",))
    results = c.fetchall()
    conn.close()

    for row in tree.get_children():
        tree.delete(row)

    for film in results:
        tree.insert("", tk.END, values=film)


# ---------------------- GUI ----------------------

root = tk.Tk()
root.title("Katalog Filmów / Seriali")
root.geometry("800x500")

# FORMULARZ
frame_form = tk.Frame(root, padx=10, pady=10)
frame_form.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(frame_form, text="Tytuł:").pack()
entry_tytul = tk.Entry(frame_form); entry_tytul.pack()

tk.Label(frame_form, text="Reżyser:").pack()
entry_rezyser = tk.Entry(frame_form); entry_rezyser.pack()

tk.Label(frame_form, text="Rok:").pack()
entry_rok = tk.Entry(frame_form); entry_rok.pack()

tk.Label(frame_form, text="Ocena:").pack()
entry_ocena = tk.Entry(frame_form); entry_ocena.pack()

tk.Button(frame_form, text="Dodaj Film", command=add_film).pack(pady=10)
tk.Button(frame_form, text="Usuń Wybrany", command=delete_film).pack(pady=5)

tk.Label(frame_form, text="Szukaj po tytule:").pack(pady=5)
entry_szukaj = tk.Entry(frame_form); entry_szukaj.pack()

tk.Button(frame_form, text="Szukaj", command=search).pack(pady=5)
tk.Button(frame_form, text="Pokaż wszystkie", command=load_data).pack(pady=5)

# TABELA
frame_table = tk.Frame(root)
frame_table.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

columns = ("ID", "Tytuł", "Reżyser", "Rok", "Ocena")
tree = ttk.Treeview(frame_table, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)

tree.pack(fill=tk.BOTH, expand=True)
tree.bind("<Double-1>", open_edit_window)

load_data()

root.mainloop()
