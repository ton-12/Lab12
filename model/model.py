import networkx as nx
from database.dao import DAO
from model.magazzino import Magazzino


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self._id_map: dict[int, Magazzino] = {}
        self._fattori_strada = {
            "autostrada": 1.0,
            "statale": 1.5,
            "sterrata": 2.0
        }
        self._best_path: list[Magazzino] = []
        self._best_cost: float = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()

        magazzini = DAO.get_all_magazzini()
        self._id_map = {m.id: m for m in magazzini}

        rotte = DAO.get_rotte_fino_anno(year)

        for r in rotte:
            m1 = self._id_map.get(r.id_magazzino1)
            m2 = self._id_map.get(r.id_magazzino2)
            if m1 is None or m2 is None:
                continue

            fattore = self._fattori_strada.get(r.tipo_strada.lower(), 1.0)
            peso = r.distanza * fattore

            if self.G.has_edge(m1, m2):
                if peso < self.G[m1][m2]["weight"]:
                    self.G[m1][m2]["weight"] = peso
            else:
                self.G.add_edge(m1, m2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None

        pesi = [data["weight"] for _, _, data in self.G.edges(data=True)]
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for _, _, data in self.G.edges(data=True):
            w = data["weight"]
            if w < soglia:
                minori += 1
            elif w > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""


    # ESERCIZIO 2 - TECNICA 1: Metodi NetworkX

    def get_shortest_path_nx(self, soglia: float) -> tuple[list[tuple[Magazzino, Magazzino, float]], float]:
        G_filtrato = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                G_filtrato.add_edge(u, v, weight=data["weight"])

        if G_filtrato.number_of_edges() < 2:
            return [], 0.0

        best_path_nodes = []
        best_cost = float("inf")

        for source, (dist_dict, path_dict) in nx.all_pairs_dijkstra(G_filtrato, weight="weight"):
            for target, path_nodes in path_dict.items():
                if len(path_nodes) >= 3:
                    cost = dist_dict[target]
                    if cost < best_cost:
                        best_cost = cost
                        best_path_nodes = path_nodes

        if not best_path_nodes:
            return [], 0.0

        archi_cammino = []
        for i in range(len(best_path_nodes) - 1):
            u = best_path_nodes[i]
            v = best_path_nodes[i + 1]
            w = G_filtrato[u][v]["weight"]
            archi_cammino.append((u, v, w))

        return archi_cammino, best_cost


    # ESERCIZIO 2 - TECNICA 2: Algoritmo Ricorsivo

    def get_shortest_path_ricorsivo(self, soglia: float) -> tuple[list[tuple[Magazzino, Magazzino, float]], float]:
        self._best_path = []
        self._best_cost = float("inf")

        adj_validi: dict[Magazzino, list[tuple[Magazzino, float]]] = {}
        for nodo in self.G.nodes():
            vicini = []
            for vicino in self.G.neighbors(nodo):
                w = self.G[nodo][vicino]["weight"]
                if w > soglia:
                    vicini.append((vicino, w))
            vicini.sort(key=lambda x: x[1])
            if vicini:
                adj_validi[nodo] = vicini

        for start_node in adj_validi:
            self._ricorsione([start_node], {start_node}, 0.0, adj_validi)

        if not self._best_path:
            return [], 0.0

        archi_cammino = []
        for i in range(len(self._best_path) - 1):
            u = self._best_path[i]
            v = self._best_path[i + 1]
            w = self.G[u][v]["weight"]
            archi_cammino.append((u, v, w))

        return archi_cammino, self._best_cost

    def _ricorsione(
        self,
        parziale: list[Magazzino],
        visitati: set[Magazzino],
        costo_corrente: float,
        adj_validi: dict[Magazzino, list[tuple[Magazzino, float]]]
    ):
        if costo_corrente >= self._best_cost:
            return

        if len(parziale) >= 3:
            self._best_cost = costo_corrente
            self._best_path = list(parziale)
            return

        ultimo = parziale[-1]
        for vicino, peso in adj_validi.get(ultimo, []):
            if vicino not in visitati:
                parziale.append(vicino)
                visitati.add(vicino)
                self._ricorsione(parziale, visitati, costo_corrente + peso, adj_validi)
                visitati.remove(vicino)
                parziale.pop()
