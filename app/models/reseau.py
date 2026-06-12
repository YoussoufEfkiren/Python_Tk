import random
import networkx as nx

VILLES = ["Casablanca", "Rabat", "Tanger", "Fès", "Marrakech", "Agadir"]

LIAISONS_BASE = [
    ("Casablanca", "Rabat"),
    ("Rabat",      "Tanger"),
    ("Rabat",      "Fès"),
    ("Casablanca", "Marrakech"),
    ("Marrakech",  "Agadir"),
    ("Casablanca", "Fès"),
    ("Tanger",     "Fès"),
    ("Fès",        "Marrakech"),
    ("Casablanca", "Agadir"),
]

POSITIONS = {
    "Tanger":     (0.22, 0.87),
    "Fès":        (0.62, 0.78),
    "Rabat":      (0.25, 0.63),
    "Casablanca": (0.30, 0.47),
    "Marrakech":  (0.47, 0.26),
    "Agadir":     (0.17, 0.09),
}


class ReseauElectrique:
    def __init__(self):
        self.graphe = nx.Graph()
        self.positions = POSITIONS
        self.initialiser()

    def initialiser(self):
        self.graphe.clear()
        for ville in VILLES:
            self.graphe.add_node(ville)
        for v1, v2 in LIAISONS_BASE:
            distance = random.randint(50, 500)
            cout = random.randint(1000, 10000)
            self.graphe.add_edge(v1, v2, distance=distance, cout=cout)

    def reinitialiser(self):
        self.initialiser()

    def get_stats(self):
        dist_totale = sum(d['distance'] for _, _, d in self.graphe.edges(data=True))
        cout_total  = sum(d['cout']     for _, _, d in self.graphe.edges(data=True))
        return {
            'nb_villes':  self.graphe.number_of_nodes(),
            'nb_liaisons': self.graphe.number_of_edges(),
            'dist_totale': dist_totale,
            'cout_total':  cout_total,
        }
