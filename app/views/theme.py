import tkinter as tk
from tkinter import ttk

FOND    = '#1A1625'   # deep purple-black background
SIDEBAR = '#211C30'   # dark purple sidebar
ACCENT  = '#C084FC'   # lavender purple accent
TEXTE   = '#EDE9F5'   # near-white with purple tint
CARTE   = '#2A2440'   # dark purple card
BORDURE = '#3D3659'   # muted purple border
SUCCES  = '#4ADE80'
ERREUR  = '#EF4444'
AVERT   = '#F59E0B'
VIOLET  = '#9B5DE5'   # brighter purple for highlights
MUTED   = '#8B87A0'   # muted lavender-gray
POLICE      = 'Segoe UI'
POLICE_MONO = 'Consolas'


def appliquer_style_ttk(root):
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure(
        'TCombobox',
        fieldbackground=CARTE,
        background=CARTE,
        foreground=TEXTE,
        arrowcolor=ACCENT,
        selectbackground='#9B5DE5',
        selectforeground='white',
        bordercolor=BORDURE,
        lightcolor=BORDURE,
        darkcolor=BORDURE,
    )
    style.map('TCombobox',
        fieldbackground=[('readonly', CARTE)],
        foreground=[('readonly', TEXTE)],
        selectbackground=[('readonly', '#9B5DE5')],
    )
    style.configure(
        'TScrollbar',
        background=BORDURE,
        troughcolor=SIDEBAR,
        arrowcolor=MUTED,
        bordercolor=SIDEBAR,
    )


def creer_bouton(parent, texte, commande, couleur_bg=None, couleur_fg=None,
                 taille=10, bold=True, padx=15, pady=7):
    if couleur_bg is None:
        couleur_bg = CARTE
    if couleur_fg is None:
        couleur_fg = TEXTE

    poids = 'bold' if bold else 'normal'
    btn = tk.Button(
        parent,
        text=texte,
        command=commande,
        font=(POLICE, taille, poids),
        bg=couleur_bg,
        fg=couleur_fg,
        activebackground=ACCENT,
        activeforeground='#1A1625',
        relief='flat',
        cursor='hand2',
        padx=padx,
        pady=pady,
        bd=0,
    )

    hover_bg = ACCENT
    hover_fg = '#1A1625'
    orig_bg  = couleur_bg
    orig_fg  = couleur_fg

    btn.bind('<Enter>', lambda e: btn.configure(bg=hover_bg, fg=hover_fg))
    btn.bind('<Leave>', lambda e: btn.configure(bg=orig_bg,  fg=orig_fg))
    return btn


def creer_header(parent, texte, bg=SIDEBAR, fg=ACCENT, hauteur=55):
    frame = tk.Frame(parent, bg=bg, height=hauteur)
    frame.pack(fill=tk.X)
    frame.pack_propagate(False)
    tk.Label(
        frame, text=texte,
        font=(POLICE, 13, 'bold'),
        bg=bg, fg=fg,
    ).pack(side=tk.LEFT, padx=15, pady=12)
    return frame


def creer_separateur_label(parent, texte, bg=SIDEBAR):
    tk.Label(
        parent, text=texte.upper(),
        font=(POLICE, 7, 'bold'),
        bg=bg, fg='#475569',
    ).pack(fill=tk.X, padx=15, pady=(14, 2))
    tk.Frame(parent, bg=BORDURE, height=1).pack(fill=tk.X, padx=15, pady=(0, 4))
