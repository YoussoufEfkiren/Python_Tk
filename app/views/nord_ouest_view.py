import tkinter as tk
import logging

from algorithms.nord_ouest import (
    SOURCES, DESTINATIONS, generer_donnees, methode_nord_ouest
)
from views.theme import (FOND, SIDEBAR, ACCENT, TEXTE, CARTE, BORDURE,
                          SUCCES, ERREUR, AVERT, VIOLET, POLICE,
                          POLICE_MONO, creer_bouton, creer_header)

logger = logging.getLogger(__name__)


class NordOuestView(tk.Toplevel):
    def __init__(self, parent, reseau):
        super().__init__(parent)
        self.reseau = reseau

        self.title("Méthode du Coin Nord-Ouest — Transport d'Énergie")
        self.geometry("780x640")
        self.configure(bg=FOND)
        self.resizable(True, True)

        self._creer_interface()
        self._centrer(parent)
        self._calculer()

    def _centrer(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width()  - 780) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 640) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    # ------------------------------------------------------------------ #
    def _creer_interface(self):
        creer_header(self, "  Méthode du Coin Nord-Ouest")

        outer = tk.Frame(self, bg=FOND, padx=20, pady=14)
        outer.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            outer,
            text=("Résout le problème de transport d'énergie électrique depuis les centrales "
                  "vers les villes. L'allocation débute depuis le coin supérieur gauche (Nord-Ouest)."),
            font=(POLICE, 10), bg=FOND, fg='#94A3B8', wraplength=720, justify='left',
        ).pack(pady=(0, 12), anchor='w')

        self._frame_resultat = tk.Frame(outer, bg=FOND)
        self._frame_resultat.pack(fill=tk.BOTH, expand=True)

        btn_frame = tk.Frame(outer, bg=FOND)
        btn_frame.pack(pady=10)

        creer_bouton(btn_frame, "  Nouvelles données", self._calculer,
                     couleur_bg=ACCENT, couleur_fg='#0F172A', taille=10).pack(side=tk.LEFT, padx=6)
        creer_bouton(btn_frame, "  Fermer",            self.destroy,
                     couleur_bg='#334155', taille=10).pack(side=tk.LEFT, padx=6)

    # ------------------------------------------------------------------ #
    def _calculer(self):
        for w in self._frame_resultat.winfo_children():
            w.destroy()

        try:
            offres, demandes, couts = generer_donnees()
            allocation, cout_total  = methode_nord_ouest(offres, demandes, couts)
            self._afficher(offres, demandes, couts, allocation, cout_total)
        except Exception as e:
            logger.exception("Erreur Nord-Ouest")
            tk.Label(self._frame_resultat, text=f"Erreur : {e}",
                     font=(POLICE, 10), bg=FOND, fg=ERREUR).pack(anchor='w')

    # ------------------------------------------------------------------ #
    def _afficher(self, offres, demandes, couts, allocation, cout_total):
        n_src  = len(SOURCES)
        n_dest = len(DESTINATIONS)

        # ---------- Tableau des coûts ----------
        self._tableau(
            self._frame_resultat,
            "Tableau des Coûts Unitaires (DH/MWh)",
            offres, demandes, couts,
            allocation=None,
        )

        tk.Frame(self._frame_resultat, bg=FOND, height=10).pack()

        # ---------- Tableau d'allocation ----------
        self._tableau(
            self._frame_resultat,
            "Tableau d'Allocation — Méthode Nord-Ouest",
            offres, demandes, couts,
            allocation=allocation,
        )

        tk.Frame(self._frame_resultat, bg=FOND, height=10).pack()

        # ---------- Résumé ----------
        card = tk.Frame(self._frame_resultat, bg=CARTE, padx=18, pady=14)
        card.pack(fill=tk.X)

        tk.Label(card, text="Résumé de la Solution",
                 font=(POLICE, 11, 'bold'), bg=CARTE, fg=ACCENT).pack(anchor='w')
        tk.Frame(card, bg=BORDURE, height=1).pack(fill=tk.X, pady=6)

        cout_frame = tk.Frame(card, bg=CARTE)
        cout_frame.pack(anchor='w')
        tk.Label(cout_frame, text="Coût total de transport :",
                 font=(POLICE, 11), bg=CARTE, fg='#94A3B8').pack(side=tk.LEFT)
        tk.Label(cout_frame, text=f"  {cout_total:,} DH",
                 font=(POLICE, 14, 'bold'), bg=CARTE, fg=SUCCES).pack(side=tk.LEFT)

    # ------------------------------------------------------------------ #
    def _tableau(self, parent, titre, offres, demandes, couts, allocation):
        card = tk.Frame(parent, bg=CARTE, padx=16, pady=12)
        card.pack(fill=tk.X)

        tk.Label(card, text=titre, font=(POLICE, 10, 'bold'),
                 bg=CARTE, fg=ACCENT).pack(anchor='w', pady=(0, 8))

        grid = tk.Frame(card, bg=CARTE)
        grid.pack(anchor='w')

        C_W = 14   # cell width
        H_W = 18   # header width

        # Ligne d'en-tête colonnes
        tk.Label(grid, text="", width=H_W, bg='#0F172A', fg=TEXTE,
                 font=(POLICE_MONO, 8, 'bold')).grid(row=0, column=0, padx=2, pady=2)

        for j, dest in enumerate(DESTINATIONS):
            bg = '#0F172A'
            tk.Label(grid, text=dest, width=C_W, bg=bg, fg=ACCENT,
                     font=(POLICE_MONO, 8, 'bold'), wraplength=100).grid(row=0, column=j+1, padx=2, pady=2)

        tk.Label(grid, text="OFFRE", width=C_W, bg='#0F172A', fg=AVERT,
                 font=(POLICE_MONO, 8, 'bold')).grid(row=0, column=len(DESTINATIONS)+1, padx=2, pady=2)

        # Lignes sources
        for i, src in enumerate(SOURCES):
            row_bg = CARTE if i % 2 == 0 else '#243044'

            tk.Label(grid, text=src, width=H_W, bg='#0F172A', fg=TEXTE,
                     font=(POLICE_MONO, 8, 'bold'), anchor='w').grid(row=i+1, column=0, padx=2, pady=2)

            for j in range(len(DESTINATIONS)):
                if allocation is None:
                    txt = str(couts[i][j])
                    fg  = TEXTE
                    bg  = row_bg
                else:
                    val = allocation[i][j]
                    txt = str(val) if val > 0 else "—"
                    fg  = SUCCES if val > 0 else '#475569'
                    bg  = '#0D2818' if val > 0 else row_bg

                tk.Label(grid, text=txt, width=C_W, bg=bg, fg=fg,
                         font=(POLICE_MONO, 9, 'bold' if (allocation and allocation[i][j] > 0) else 'normal'),
                         relief='ridge', bd=1).grid(row=i+1, column=j+1, padx=2, pady=2)

            tk.Label(grid, text=str(offres[i]), width=C_W, bg='#0F172A', fg=AVERT,
                     font=(POLICE_MONO, 8, 'bold')).grid(
                row=i+1, column=len(DESTINATIONS)+1, padx=2, pady=2)

        # Ligne DEMANDE
        tk.Label(grid, text="DEMANDE", width=H_W, bg='#0F172A', fg=AVERT,
                 font=(POLICE_MONO, 8, 'bold')).grid(
            row=len(SOURCES)+1, column=0, padx=2, pady=2)

        for j, dem in enumerate(demandes):
            tk.Label(grid, text=str(dem), width=C_W, bg='#0F172A', fg=AVERT,
                     font=(POLICE_MONO, 8, 'bold')).grid(
                row=len(SOURCES)+1, column=j+1, padx=2, pady=2)

        tk.Label(grid, text=str(sum(offres)), width=C_W, bg='#0F172A', fg='#64748B',
                 font=(POLICE_MONO, 8)).grid(
            row=len(SOURCES)+1, column=len(DESTINATIONS)+1, padx=2, pady=2)
