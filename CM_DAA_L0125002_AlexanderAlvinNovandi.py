"""
L0125002_ALEXANDER ALVIN NOVANDI

Program dinamis (Bellman-Ford lapis) untuk lintasan terpendek single-source

Rumusan (Soal 4):
  tahap k      : jumlah ruas (sisi) yang dipakai, k = 0 .. n-1
  status f_k(v): biaya minimum s -> v dengan paling banyak k ruas
  basis        : f_0(s) = 0, f_0(v) = INF untuk v != s
  rekurens     : f_k(v) = min{ f_{k-1}(v), min_{(u,v) in E} f_{k-1}(u) + w(u,v) }
  berhenti     : jika f_k == f_{k-1} (tidak ada perubahan lagi), atau k = n-1
Bobot w >= 0 (travel_time dalam detik), sehingga prinsip optimalitas berlaku.

Cara jalan (dari folder proyek tim):
  python dp_shortest_path_surakarta.py  #instansi 6 simpul (Soal 4)
  python dp_shortest_path_surakarta.py --full  #graf penuh, depot -> RS Brayat Minulya
"""
import sys
from pathlib import Path

INF = float('inf')


def dp_shortest_path(nodes, edges, s):
    """nodes: daftar simpul; edges: daftar (u, v, w) berarah dengan w >= 0; s: simpul asal.
    Mengembalikan (f, pred, layers, relax_tests), f = jarak akhir, pred = pendahulu."""
    if any(w < 0 for _, _, w in edges):
        raise ValueError("DP ini mengasumsikan bobot nonnegatif")
    n = len(nodes)
    f = {v: INF for v in nodes}  #f_0
    f[s] = 0.0
    pred = {v: None for v in nodes}
    layers = [dict(f)]
    relax_tests = 0
    for k in range(1, n):  #tahap k = 1 .. n-1
        fk = dict(f)  #f_k mulai dari f_{k-1} (kasus "tidak menambah ruas")
        pk = dict(pred)
        changed = False
        for u, v, w in edges:
            relax_tests += 1
            if f[u] + w < fk[v]: #memakai nilai tahap k-1 (f), bukan fk
                fk[v] = f[u] + w
                pk[v] = u
                changed = True
        f, pred = fk, pk
        layers.append(dict(f))
        if not changed: #tahap berikutnya tidak akan berubah lagi
            break
    return f, pred, layers, relax_tests


def rekonstruksi(pred, s, t):
    if pred.get(t) is None and t != s:
        return []
    path, v, guard = [t], t, 0
    while v != s and guard <= len(pred):
        v = pred[v]
        path.append(v)
        guard += 1
    return list(reversed(path))


def instansi_6_simpul():
    from src.graph_io import load_graph_fast
    G = load_graph_fast()
    C = [9471329537, 5541859626, 5541859631, 5541859386, 9471329544, 9471329538]
    H = G.subgraph(C)
    edges = [(u, v, float(d['travel_time'])) for u, v, d in H.edges(data=True)]
    return C, edges, 9471329544, 5541859631, G


def main():
    if '--full' in sys.argv:
        from src.graph_io import load_graph_fast
        G = load_graph_fast()
        best = {}
        for u, v, d in G.edges(data=True):
            if u == v:
                continue
            w = float(d['travel_time'])
            if (u, v) not in best or w < best[(u, v)]:
                best[(u, v)] = w
        edges = [(u, v, w) for (u, v), w in best.items()]
        nodes = list(G.nodes())
        s = 9471329544
        t = 3368320757 #RS PKU Muhammadiyah Surakarta 
        import time
        t0 = time.perf_counter()
        f, pred, layers, rt = dp_shortest_path(nodes, edges, s)
        dt = time.perf_counter() - t0
        print('graf penuh: n =', len(nodes), 'm =', len(edges))
        print('lapisan yang dihitung:', len(layers) - 1, '| uji relaksasi:', rt, '| waktu: %.2f s' % dt)
        print('f(t) =', round(f[t], 2), 'detik; rute (jumlah simpul):', len(rekonstruksi(pred, s, t)))
        return

    C, edges, s, t, G = instansi_6_simpul()
    name = {v: 'N%d' % i for i, v in enumerate(C)}
    f, pred, layers, rt = dp_shortest_path(C, edges, s)
    print('Tabel f_k(v) (detik), INF = tak terjangkau')
    for k, fk in enumerate(layers):
        print('k=%d ' % k, {name[v]: (round(fk[v], 2) if fk[v] < INF else 'INF') for v in C})
    print('lapisan dihitung:', len(layers) - 1, '| uji relaksasi:', rt)
    path = rekonstruksi(pred, s, t)
    print('rute:', ' -> '.join(name[v] for v in path), '| biaya =', round(f[t], 2), 'detik')


if __name__ == '__main__':
    main()
