import tkinter as tk
from tkinter import ttk, messagebox
import logging

from algorithms.dijkstra import executer_dijkstra
from models.reseau import VILLES
from views.theme import (FOND, SIDEBAR, ACCENT, TEXTE, CARTE, BORDURE,
                          SUCCES, ERREUR, AVERT, POLICE, creer_bouton, creer_header)

logger = logging.getLogger(__name__)


class DijkstraView(tk.Toplevel):
    def __init__(self, parent, reseau):
        super().__init__(parent)
        self.reseau  = reseau
        self._parent = parent

        self.title("Algorithme de Dijkstra — Chemin Optimal")
        self.geometry("560x500")
        self.configure(bg=FOND)
        self.resizable(False, False)
        self.grab_set()

        self._creer_interface()
        self._centrer(parent)

    def _centrer(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width()  - 560) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 500) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    # ------------------------------------------------------------------ #
    def _creer_interface(self):
        creer_header(self, "  Algorithme de Dijkstra")

        outer = tk.Frame(self, bg=FOND, padx=25, pady=18)
        outer.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            outer,
            text="Calcule le chemin de distance minimale entre deux villes du réseau.",
            font=(POLICE, 10), bg=FOND, fg='#94A3B8', wraplength=490,
        ).pack(pady=(0, 16))

        # Formulaire de sélection
        form = tk.Frame(outer, bg=CARTE, padx=22, pady=18)
        form.pack(fill=tk.X)

        self._combo_source = self._ligne_combo(form, "Ville de départ :", VILLES[0], 0)
        self._combo_dest   = self._ligne_combo(form, "Ville d'arrivée :", VILLES[1], 1)

        # Boutons
        btn_frame = tk.Frame(outer, bg=FOND)
        btn_frame.pack(pady=16)

        creer_bouton(btn_frame, "  Calculer", self._calculer,
                     couleur_bg=ACCENT, couleur_fg='#0F172A', taille=11).pack(side=tk.LEFT, padx=6)
        creer_bouton(btn_frame, "  Fermer",   self.destroy,
                     couleur_bg='#334155', taille=11).pack(side=tk.LEFT, padx=6)

        # Zone de résultat
        self._frame_resultat = tk.Frame(outer, bg=FOND)
        self._frame_resultat.pack(fill=tk.BOTH, expand=True)

    def _ligne_combo(self, parent, label, defaut, row):
        tk.Label(parent, text=label, font=(POLICE, 10, 'bold'),
                 bg=CARTE, fg=TEXTE).grid(row=row, column=0, sticky='w', pady=10, padx=(0, 15))
        combo = ttk.Combobox(parent, values=VILLES, state='readonly',
                              font=(POLICE, 10), width=22)
        combo.set(defaut)
        combo.grid(row=row, column=1, pady=10)
        return combo

    # ------------------------------------------------------------------ #
    def _calculer(self):
        source = self._combo_source.get()
        dest   = self._combo_dest.get()

        if source == dest:
            messagebox.showwarning(
                "Entrée invalide",
                "La ville de départ et la ville d'arrivée doivent être différentes.",
                parent=self,
            )
            return

        res = executer_dijkstra(self.reseau.graphe, source, dest)
        self._afficher_resultat(res)

    def _afficher_resultat(self, res):
        for w in self._frame_resultat.winfo_children():
            w.destroy()

        if not res['succes']:
            tk.Label(
                self._frame_resultat,
                text=f"  {res['erreur']}",
                font=(POLICE, 10), bg=FOND, fg=ERREUR,
            ).pack(anchor='w')
            return

        chemin   = res['chemin']
        distance = res['distance']
        cout     = res['cout']

        card = tk.Frame(self._frame_resultat, bg=CARTE, padx=18, pady=14)
        card.pack(fill=tk.X)

        tk.Label(card, text="Résultat — Chemin Optimal",
                 font=(POLICE, 11, 'bold'), bg=CARTE, fg=ACCENT).pack(anchor='w')
        tk.Frame(card, bg=BORDURE, height=1).pack(fill=tk.X, pady=8)

        chemin_str = "  →  ".join(chemin)
        tk.Label(card, text=chemin_str,
                 font=(POLICE, 10, 'bold'), bg=CARTE, fg=AVERT,
                 wraplength=480, justify='left').pack(anchor='w', pady=4)

        for label, val in [
            ("Distance totale :", f"{distance} km"),
            ("Coût estimé :",     f"{cout:,} DH"),
            ("Nombre d'étapes :", str(len(chemin) - 1)),
        ]:
            row = tk.Frame(card, bg=CARTE)
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=label,    font=(POLICE, 10),          bg=CARTE, fg='#94A3B8').pack(side=tk.LEFT)
            tk.Label(row, text=f"  {val}", font=(POLICE, 10, 'bold'), bg=CARTE, fg=TEXTE).pack(side=tk.LEFT)

        creer_bouton(
            self._frame_resultat,
            "  Voir sur le graphe",
            lambda: self._voir_graphe(chemin),
            couleur_bg=VIOLET, taille=10,
        ).pack(pady=(12, 0), anchor='w')

    def _voir_graphe(self, chemin):
        from views.graph_view import GraphView
        GraphView(
            self._parent, self.reseau,
            chemin=chemin,
            titre=f"Dijkstra : {chemin[0]} → {chemin[-1]}",
        )
