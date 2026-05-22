from typing import Dict, List
from csv import writer
import random
import os
import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, messagebox
import json
import customtkinter as ctk

# ── Palette ────────────────────────────────────────────────────────────────────
CREMA    = "#FFF6DE"   # sfondo generale
TEAL     = "#8BDFDD"   # accento primario / header tabella
ARANCIO  = "#F48F68"   # bottoni azione / CTA
GIALLO   = "#FFE394"   # accento secondario / card
TESTO    = "#3A3A3A"   # testo scuro

# ── CustomTkinter setup ────────────────────────────────────────────────────────
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

FOLDER_PATH  = os.path.dirname(os.path.abspath(__file__))
PERCORSO_FILE = os.path.join(FOLDER_PATH, "magazzino.json")

# ===============================================================================
# LOGICA (invariata, solo messagebox → CTkMessagebox non richiesto)
# ===============================================================================

def salva_dati(prodotti: List[Dict]):
    if not os.path.exists(FOLDER_PATH):
        os.makedirs(FOLDER_PATH)
    with open(PERCORSO_FILE, "w", encoding="utf-8") as f:
        json.dump(prodotti, f, ensure_ascii=False, indent=2)


def carica_dati() -> List[Dict]:
    if not os.path.exists(PERCORSO_FILE):
        return []
    try:
        with open(PERCORSO_FILE, "r", encoding="utf-8") as f:
            contenuto = f.read().strip()
        if not contenuto:
            return []
        prodotti = json.loads(contenuto)
        chiavi = {"id", "nome", "quantita", "prezzo_A", "prezzo_V", "venduti"}
        return [p for p in prodotti if chiavi.issubset(p.keys())]
    except (json.JSONDecodeError, ValueError) as e:
        messagebox.showerror("Errore caricamento", f"File JSON corrotto:\n{e}")
        return []


def aggiungi_prodotto_logic(prodotti, nome, quantita_str, prezzo_ac_str, prezzo_v_str):
    if not all([nome, quantita_str, prezzo_ac_str, prezzo_v_str]):
        messagebox.showerror("Errore", "Tutti i campi devono essere compilati!")
        return False
    try:
        quantita  = int(quantita_str)
        prezzoAc  = float(prezzo_ac_str.strip().replace(",", "."))
        prezzoV   = float(prezzo_v_str.strip().replace(",", "."))
        if quantita < 0 or prezzoAc < 0 or prezzoV < 0:
            messagebox.showerror("Errore", "I numeri non possono essere negativi!")
            return False
    except ValueError:
        messagebox.showerror("Errore", "Inserisci numeri validi per quantità e prezzi.")
        return False

    nome_f = nome.strip().title()
    for p in prodotti:
        if p["nome"] == nome_f:
            p["quantita"]  += quantita
            p["prezzo_A"]   = prezzoAc
            p["prezzo_V"]   = prezzoV
            salva_dati(prodotti)
            messagebox.showinfo("Aggiornato", f"'{nome_f}' aggiornato!")
            return True

    prodotti.append({"id": random.randint(1000,9999), "nome": nome_f,
                     "quantita": quantita, "prezzo_A": prezzoAc,
                     "prezzo_V": prezzoV, "venduti": 0})
    salva_dati(prodotti)
    messagebox.showinfo("Successo", f"'{nome_f}' aggiunto!")
    return True


def vendi_prodotto_logic(prodotti, nome, quantita_str):
    if not nome or not quantita_str:
        messagebox.showerror("Errore", "Compila nome e quantità!")
        return False
    try:
        qta = int(quantita_str)
        if qta <= 0:
            messagebox.showerror("Errore", "La quantità deve essere > 0.")
            return False
    except ValueError:
        messagebox.showerror("Errore", "Inserisci un intero valido.")
        return False

    nome_f = nome.strip().title()
    for p in prodotti:
        if p["nome"] == nome_f:
            if qta <= p["quantita"]:
                p["quantita"] -= qta
                p["venduti"]  += qta
                salva_dati(prodotti)
                messagebox.showinfo("Venduto", "Vendita effettuata!")
                return True
            else:
                messagebox.showerror("Errore", f"Solo {p['quantita']} disponibili.")
                return False
    messagebox.showerror("Errore", "Prodotto non trovato.")
    return False


def mostra_report_logic(prodotti):
    if not prodotti:
        messagebox.showwarning("Attenzione", "Nessun dato per il report.")
        return
    df = pd.DataFrame(prodotti)
    df['totale_speso']    = (df['quantita'] + df['venduti']) * df['prezzo_A']
    df['totale_fatturato'] = df['venduti'] * df['prezzo_V']
    speso     = df['totale_speso'].sum()
    fatturato = df['totale_fatturato'].sum()
    diff      = fatturato - speso

    messagebox.showinfo("Report Finanziario",
        f"Totale Speso:    {speso:.2f}€\n"
        f"Fatturato:       {fatturato:.2f}€\n"
        f"{'─'*36}\n"
        f"Risultato: {diff:.2f}€ ({'Utile' if diff >= 0 else 'Perdita'})")

    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor(CREMA)
    ax.set_facecolor(CREMA)
    bars = ax.bar(['Totale Speso', 'Fatturato'], [speso, fatturato],
                  color=[TEAL, ARANCIO], width=0.5, edgecolor="white", linewidth=1.5)
    ax.set_title("Andamento Finanziario", fontsize=13, fontweight="bold", color=TESTO, pad=12)
    ax.set_ylabel("Euro (€)", color=TESTO)
    ax.tick_params(colors=TESTO)
    for spine in ax.spines.values():
        spine.set_edgecolor("#DDDDDD")
    colore_box = "#d4edda" if diff >= 0 else "#f8d7da"
    fig.text(0.5, 0.02, f"Differenza: {diff:.2f}€", ha="center", fontsize=11,
             bbox={"facecolor": colore_box, "alpha": 0.8, "pad": 5, "edgecolor": "none"})
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.show()


def importa_json_logic(prodotti):
    percorso = filedialog.askopenfilename(
        title="Seleziona JSON da importare",
        filetypes=[("File JSON", "*.json"), ("Tutti i file", "*.*")])
    if not percorso:
        return False
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            contenuto = f.read().strip()
        if not contenuto:
            messagebox.showwarning("Attenzione", "File vuoto.")
            return False
        nuovi = json.loads(contenuto)
        chiavi = {"id", "nome", "quantita", "prezzo_A", "prezzo_V", "venduti"}
        validi = [p for p in nuovi if chiavi.issubset(p.keys())]
        if not validi:
            messagebox.showerror("Errore", "Nessun prodotto valido trovato.")
            return False
        aggiunti = aggiornati = 0
        for nuovo in validi:
            nome_f = nuovo["nome"].strip().title()
            es = next((p for p in prodotti if p["nome"] == nome_f), None)
            if es:
                es["quantita"] += nuovo["quantita"]
                es["venduti"]  += nuovo["venduti"]
                es["prezzo_A"]  = nuovo["prezzo_A"]
                es["prezzo_V"]  = nuovo["prezzo_V"]
                aggiornati += 1
            else:
                nuovo["nome"] = nome_f
                prodotti.append(nuovo)
                aggiunti += 1
        salva_dati(prodotti)
        messagebox.showinfo("Importazione completata",
                            f"Aggiunti: {aggiunti}  |  Aggiornati: {aggiornati}")
        return True
    except (json.JSONDecodeError, ValueError) as e:
        messagebox.showerror("Errore", f"JSON corrotto:\n{e}")
    except OSError as e:
        messagebox.showerror("Errore", f"Impossibile leggere:\n{e}")
    return False


def esporta_csv_logic(prodotti):
    if not prodotti:
        messagebox.showwarning("Attenzione", "Nessun prodotto da esportare.")
        return
    percorso = filedialog.asksaveasfilename(
        title="Salva CSV", defaultextension=".csv", initialfile="magazzino.csv",
        filetypes=[("File CSV", "*.csv"), ("Tutti i file", "*.*")])
    if not percorso:
        return
    try:
        with open(percorso, "w", newline="", encoding="utf-8-sig") as f:
            w = writer(f)
            w.writerow(["ID","Nome","Prezzo Acquisto (€)","Prezzo Vendita (€)","Disponibili","Venduti"])
            for p in prodotti:
                w.writerow([p["id"], p["nome"], f"{p['prezzo_A']:.2f}",
                            f"{p['prezzo_V']:.2f}", p["quantita"], p["venduti"]])
        messagebox.showinfo("Esportazione completata", f"CSV salvato in:\n{percorso}")
    except OSError as e:
        messagebox.showerror("Errore", f"Impossibile salvare:\n{e}")


# ===============================================================================
# HELPERS UI
# ===============================================================================

def label(parent, text, size=13, bold=False, color=TESTO):
    return ctk.CTkLabel(parent, text=text,
                        font=ctk.CTkFont(size=size, weight="bold" if bold else "normal"),
                        text_color=color)

def entry(parent, placeholder="", width=180):
    return ctk.CTkEntry(parent, placeholder_text=placeholder, width=width,
                        fg_color="white", border_color=TEAL, border_width=2,
                        text_color=TESTO, corner_radius=8)

def btn_primary(parent, text, command, width=200):
    return ctk.CTkButton(parent, text=text, command=command,
                         fg_color=ARANCIO, hover_color="#e07550",
                         text_color="white", corner_radius=10,
                         font=ctk.CTkFont(size=13, weight="bold"), width=width)

def btn_secondary(parent, text, command, width=180):
    return ctk.CTkButton(parent, text=text, command=command,
                         fg_color=TEAL, hover_color="#6cc8c6",
                         text_color=TESTO, corner_radius=10,
                         font=ctk.CTkFont(size=12), width=width)

def card(parent, **kwargs):
    return ctk.CTkFrame(parent, fg_color=GIALLO, corner_radius=14, **kwargs)


# ===============================================================================
# TABELLA (ttk.Treeview stilizzata — CTk non ha Treeview nativo)
# ===============================================================================

def build_tabella(parent):
    import tkinter.ttk as ttk

    style = tk.ttk.Style()
    style.theme_use("clam")
    style.configure("Mag.Treeview",
                    background="white", foreground=TESTO,
                    rowheight=28, fieldbackground="white",
                    font=("Helvetica", 11))
    style.configure("Mag.Treeview.Heading",
                    background=TEAL, foreground=TESTO,
                    font=("Helvetica", 11, "bold"), relief="flat")
    style.map("Mag.Treeview",
              background=[("selected", ARANCIO)],
              foreground=[("selected", "white")])

    colonne = ("id", "nome", "prezzo_a", "prezzo_v", "quantita", "venduti")
    tree = ttk.Treeview(parent, columns=colonne, show="headings",
                        height=14, style="Mag.Treeview")
    intestazioni = {"id": ("ID", 55), "nome": ("Nome Prodotto", 160),
                    "prezzo_a": ("Acq. €", 80), "prezzo_v": ("Vend. €", 80),
                    "quantita": ("Disponibili", 90), "venduti": ("Venduti", 80)}
    for col, (testo, w) in intestazioni.items():
        tree.heading(col, text=testo)
        tree.column(col, width=w, anchor="center" if col != "nome" else "w")

    # righe alternate
    tree.tag_configure("pari",   background="#FFFDF5")
    tree.tag_configure("dispari", background="white")

    sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True, padx=(10,0), pady=10)
    sb.pack(side="left", fill="y", pady=10, padx=(0,10))
    return tree


def aggiorna_tabella(tree, prodotti):
    for row in tree.get_children():
        tree.delete(row)
    for i, p in enumerate(prodotti):
        tag = "pari" if i % 2 == 0 else "dispari"
        tree.insert("", "end", tags=(tag,), values=(
            p["id"], p["nome"],
            f"{p['prezzo_A']:.2f}€", f"{p['prezzo_V']:.2f}€",
            p["quantita"], p["venduti"]))


# ===============================================================================
# MAIN GUI
# ===============================================================================

def main_gui():
    prodotti = carica_dati()

    root = ctk.CTk()
    root.title("  Gestionale Magazzino")
    root.geometry("820x620")
    root.configure(fg_color=CREMA)

    # ── Header ─────────────────────────────────────────────────────────────────
    header = ctk.CTkFrame(root, fg_color=TEAL, corner_radius=0, height=56)
    header.pack(fill="x")
    header.pack_propagate(False)
    ctk.CTkLabel(header, text="📦  Gestionale Magazzino",
                 font=ctk.CTkFont(size=20, weight="bold"),
                 text_color=TESTO).pack(side="left", padx=20, pady=10)

    # ── TabView ────────────────────────────────────────────────────────────────
    tabs = ctk.CTkTabview(root, fg_color=CREMA,
                          segmented_button_fg_color=GIALLO,
                          segmented_button_selected_color=ARANCIO,
                          segmented_button_selected_hover_color="#e07550",
                          segmented_button_unselected_color=GIALLO,
                          segmented_button_unselected_hover_color="#f5d870",
                          text_color=TESTO,
                          corner_radius=12)
    tabs.pack(fill="both", expand=True, padx=14, pady=(10, 14))
    tabs.add("  Operazioni  ")
    tabs.add("  Inventario & Report  ")

    # ════════════════════════════════════════════════════════════════════════════
    # SCHEDA 1 — OPERAZIONI
    # ════════════════════════════════════════════════════════════════════════════
    tab_op = tabs.tab("  Operazioni  ")

    # Card Aggiungi
    c_add = card(tab_op)
    c_add.pack(fill="x", padx=10, pady=(10, 6))

    label(c_add, "➕  Aggiungi / Aggiorna Prodotto", size=14, bold=True).grid(
        row=0, column=0, columnspan=4, sticky="w", padx=14, pady=(10, 6))

    label(c_add, "Nome").grid(row=1, column=0, sticky="w", padx=14, pady=4)
    e_nome = entry(c_add, "Es: Scarpe Nike", width=200)
    e_nome.grid(row=1, column=1, padx=8, pady=4)

    label(c_add, "Quantità").grid(row=1, column=2, sticky="w", padx=8, pady=4)
    e_qta = entry(c_add, "Es: 10", width=100)
    e_qta.grid(row=1, column=3, padx=8, pady=4)

    label(c_add, "Prezzo Acquisto €").grid(row=2, column=0, sticky="w", padx=14, pady=4)
    e_pac = entry(c_add, "Es: 25.50", width=200)
    e_pac.grid(row=2, column=1, padx=8, pady=4)

    label(c_add, "Prezzo Vendita €").grid(row=2, column=2, sticky="w", padx=8, pady=4)
    e_pv = entry(c_add, "Es: 49.90", width=100)
    e_pv.grid(row=2, column=3, padx=8, pady=4)

    def salva_e_pulisci():
        ok = aggiungi_prodotto_logic(prodotti,
             e_nome.get(), e_qta.get(), e_pac.get(), e_pv.get())
        if ok:
            for e in (e_nome, e_qta, e_pac, e_pv):
                e.delete(0, "end")
            aggiorna_tabella(tree, prodotti)

    btn_primary(c_add, "💾  Salva Prodotto", salva_e_pulisci, width=220).grid(
        row=3, column=0, columnspan=4, pady=12)

    # Card Vendi
    c_vendi = card(tab_op)
    c_vendi.pack(fill="x", padx=10, pady=(6, 10))

    label(c_vendi, "🛒  Vendi Prodotto", size=14, bold=True).grid(
        row=0, column=0, columnspan=4, sticky="w", padx=14, pady=(10, 6))

    label(c_vendi, "Nome Prodotto").grid(row=1, column=0, sticky="w", padx=14, pady=4)
    e_vnome = entry(c_vendi, "Es: Scarpe Nike", width=200)
    e_vnome.grid(row=1, column=1, padx=8, pady=4)

    label(c_vendi, "Quantità").grid(row=1, column=2, sticky="w", padx=8, pady=4)
    e_vqta = entry(c_vendi, "Es: 2", width=100)
    e_vqta.grid(row=1, column=3, padx=8, pady=4)

    def vendi_e_pulisci():
        ok = vendi_prodotto_logic(prodotti, e_vnome.get(), e_vqta.get())
        if ok:
            e_vnome.delete(0, "end")
            e_vqta.delete(0, "end")
            aggiorna_tabella(tree, prodotti)

    btn_primary(c_vendi, "✅  Conferma Vendita", vendi_e_pulisci, width=220).grid(
        row=2, column=0, columnspan=4, pady=12)

    # ════════════════════════════════════════════════════════════════════════════
    # SCHEDA 2 — INVENTARIO
    # ════════════════════════════════════════════════════════════════════════════
    tab_inv = tabs.tab("  Inventario & Report  ")

    frame_tree = ctk.CTkFrame(tab_inv, fg_color="white", corner_radius=12)
    frame_tree.pack(fill="both", expand=True, padx=10, pady=(10, 6))

    tree = build_tabella(frame_tree)
    aggiorna_tabella(tree, prodotti)

    # Bottoni in basso
    frame_btn = ctk.CTkFrame(tab_inv, fg_color=CREMA)
    frame_btn.pack(pady=(4, 10))

    btn_primary(frame_btn, "📊  Report & Grafico",
                lambda: mostra_report_logic(prodotti), width=190).pack(side="left", padx=6)

    btn_secondary(frame_btn, "📂  Importa JSON",
                  lambda: [importa_json_logic(prodotti), aggiorna_tabella(tree, prodotti)],
                  width=160).pack(side="left", padx=6)

    btn_secondary(frame_btn, "⬇  Esporta CSV",
                  lambda: esporta_csv_logic(prodotti), width=150).pack(side="left", padx=6)
                  

    root.mainloop()


if __name__ == "__main__":
    main_gui()