import tkinter as tk
import logging
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import networkx as nx

from views.theme import (FOND, SIDEBAR, ACCENT, TEXTE, CARTE, BORDURE,
                          SUCCES, ERREUR, AVERT, VIOLET, POLICE)

logger = logging.getLogger(__name__)


class GraphView(tk.Toplevel):
    """Fenêtre de visualisation du réseau électrique."""

    def __init__(self, parent, reseau, chemin=None, acm=None,
                 titre="Réseau Électrique du Maroc"):
        super().__init__(parent)
        self.reseau = reseau
        self.chemin = chemin or []
        self.acm    = acm
        self.titre  = titre
        self._fig   = None

        self.title(titre)
        self.geometry("950x660")
        self.configure(bg=FOND)
        self.resizable(True, True)
        self.protocol("WM_DELETE_WINDOW", self._fermer)

        self._creer_interface()
        self._centrer(parent)

    # ------------------------------------------------------------------ #
    def _centrer(self, parent):
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_x(), parent.winfo_y()
        x = px + (pw - 950) // 2
        y = py + (ph - 660) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _fermer(self):
        if self._fig:
            plt.close(self._fig)
        self.destroy()

    # ------------------------------------------------------------------ #
    def _creer_interface(self):
        # En-tête
        header = tk.Frame(self, bg=SIDEBAR, height=52)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(
            header, text=f"  {self.titre}",
            font=(POLICE, 13, 'bold'), bg=SIDEBAR, fg=ACCENT,
        ).pack(side=tk.LEFT, padx=15, pady=10)
        tk.Button(
            header, text='Fermer',
            command=self._fermer,
            font=(POLICE, 9), bg=ERREUR, fg='white',
            relief='flat', cursor='hand2', padx=12, pady=4,
        ).pack(side=tk.RIGHT, padx=15, pady=12)

        self._dessiner_graphe()

    # ------------------------------------------------------------------ #
    def _dessiner_graphe(self):
        G   = self.reseau.graphe
        pos = self.reseau.positions

        self._fig, ax = plt.subplots(figsize=(11, 7.5), facecolor='#1E293B')
        ax.set_facecolor('#1E293B')

        # --- Couleurs des arêtes ---
        chemin_aretes = set()
        acm_aretes    = set()

        if self.chemin and len(self.chemin) > 1:
            for k in range(len(self.chemin) - 1):
                u, v = self.chemin[k], self.chemin[k + 1]
                chemin_aretes.add((u, v))
                chemin_aretes.add((v, u))

        if self.acm:
            for u, v in self.acm.edges():
                acm_aretes.add((u, v))
                acm_aretes.add((v, u))

        edge_colors = []
        edge_widths = []
        for u, v in G.edges():
            if (u, v) in chemin_aretes:
                edge_colors.append(AVERT)
                edge_widths.append(4.5)
            elif (u, v) in acm_aretes:
                edge_colors.append(SUCCES)
                edge_widths.append(3.5)
            else:
                edge_colors.append('#475569')
                edge_widths.append(1.8)

        # --- Couleurs des nœuds ---
        node_colors = []
        for node in G.nodes():
            if self.chemin:
                if node == self.chemin[0] or node == self.chemin[-1]:
                    node_colors.append(ERREUR)
                elif node in self.chemin:
                    node_colors.append(AVERT)
                else:
                    node_colors.append(ACCENT)
            else:
                node_colors.append(ACCENT)

        # --- Dessin ---
        nx.draw_networkx_edges(
            G, pos, ax=ax,
            edge_color=edge_colors, width=edge_widths, alpha=0.85,
        )
        nx.draw_networkx_nodes(
            G, pos, ax=ax,
            node_color=node_colors, node_size=900, alpha=0.95,
        )
        nx.draw_networkx_labels(
            G, pos, ax=ax,
            font_size=8, font_color='white', font_weight='bold',
        )

        # Étiquettes distances
        dist_labels = {(u, v): f"{d['distance']} km" for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=dist_labels, ax=ax,
            font_size=7, font_color='#CBD5E1', label_pos=0.33,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#0F172A',
                      edgecolor='none', alpha=0.75),
        )

        # Étiquettes coûts
        cout_labels = {(u, v): f"{d['cout']:,} DH" for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=cout_labels, ax=ax,
            font_size=7, font_color='#FCD34D', label_pos=0.67,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#0F172A',
                      edgecolor='none', alpha=0.75),
        )

        # Légende
        legend = [mpatches.Patch(facecolor='#475569', label='Liaison électrique')]
        if chemin_aretes:
            legend += [
                mpatches.Patch(facecolor=AVERT,  label='Chemin optimal'),
                mpatches.Patch(facecolor=ERREUR, label='Source / Destination'),
            ]
        if acm_aretes:
            legend.append(mpatches.Patch(facecolor=SUCCES, label='Arbre Couvrant Minimal'))

        ax.legend(handles=legend, loc='upper right',
                  facecolor='#0F172A', edgecolor=BORDURE,
                  labelcolor='white', fontsize=8, framealpha=0.9)

        ax.set_title(self.titre, color='white', fontsize=13, fontweight='bold', pad=14)
        ax.axis('off')
        plt.tight_layout(pad=1.0)

        # Intégration dans Tkinter
        canvas = FigureCanvasTkAgg(self._fig, master=self)
        canvas.draw()

        toolbar_frame = tk.Frame(self, bg='#1E293B')
        toolbar_frame.pack(fill=tk.X, side=tk.BOTTOM)
        toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
        toolbar.update()

        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        logger.info(f"GraphView affiché : chemin={self.chemin}, acm={self.acm is not None}")
