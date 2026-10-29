# OPTIM.md — Réduire le nombre de tours

Map de référence : `maps/challenger/01_the_impossible_dream.txt` (25 drones).
Objectif : minimiser `turns`.

---

## 1. Résultat

| Stratégie | Tours |
|---|---|
| Plan actuel (`Planner` + pénalité additive) | **61** |
| Plan actuel, chemins triés longueur croissante | 64 |
| Tous les drones sur une seule lane (`oh1→c1..3`) | 67 |
| Tous les drones sur l'autre lane (`oh4→c7..9`) | 67 |
| **Chemins courts identiques + alternance des 2 lanes** | **43** |

43 = borne inférieure démontrable (§2). L'optimum est donc atteint, et le plan
actuel est à **+42 %** (18 tours perdus).

---

## 2. Borne inférieure : 43 tours

1. `gate_hell1` a une capacité de **1** (`max_drones=1` non spécifié → défaut 1).
2. 25 drones doivent le traverser, un par tour → le 25ᵉ y entre au tour **≥ 25**.
3. Après `gate_hell1`, le trajet le plus court vers le but est :
   `ta1, ta2, m1, oh1, c1, c2, c3, fm, ft1, ft2, ft3, ft4, ft5, goal`
   = 14 sauts, dont **4 entrées en zone restreinte** (`oh1`, `c1`, `c2`, `c3`)
   qui coûtent 1 tour de plus chacune → **18 tours**.
4. Donc `makespan ≥ 25 + 18 = 43`.

Aucun plan ne peut faire mieux. Et 43 est réalisable (§5).

Pour comprendre l'objectif : `makespan = départ du dernier drone + temps de
trajet du dernier + bulles`. Tout le reste (moyennes, somme des mouvements) est
secondaire — seul le **dernier** drone compte.

---

## 3. Métriques du plan actuel (61 tours)

```
turns=61  moves=543  min_moves=449
```

Longueurs de chemins produites par `Planner` (décroissantes) :

```
24, 23, 22, 22, 21, 21, 19, 18, 18, 17, 17, 17, 17, 17, 16 ×11
```

14 drones sur 25 prennent un détour alors que 16 hubs suffisent. Le chemin le
plus court (16 hubs / 15 sauts / 19 tours) :

```
start, gate_hell1, maze_trap_a1, maze_trap_a2, micro_gate1,
overflow_hell1, conv_restricted1, conv_restricted2, conv_restricted3,
final_merge, final_torture1, final_torture2, final_torture3,
final_torture4, final_torture5, impossible_goal
```

Arrivées (plan actuel) : D1→36, D7→30 (premier arrivé), D15→47, … D25→61.
Retard croissant de +6 à +22 par rapport à `18 + id`.

Tours inoccupés sur les hubs critiques (sur 61) :

| hub | inoccupé |
|---|---|
| `gate_hell1` | 20 |
| `micro_gate1` | 34 |
| `false_hope3` | 57 |
| `conv_restricted1` | 43 |
| `conv_restricted4` | 47 |
| `conv_restricted7` | 43 |
| `final_merge` | 36 |
| `final_torture2` / `5` | 36 |

`gate_hell1` est occupé **41 tours pour 25 drones** : occupé ≠ productif.
Un drone bloqué dessus le rend indisponible → 16 tours de débit perdus.

---

## 4. Les 4 règles du simulateur qui dictent tout

Ces règles sont dans `simulation.py` / `element.py` et expliquent 100 % des
pertes. Les connaître évite d'optimiser au mauvais endroit.

1. **Hub cap-1 bloquant.** Un drone qui ne peut pas avancer reste posé sur son
   hub et le verrouille. Un hub saturé ne « met pas en file » : il perd du débit.
2. **Entrée en zone restreinte = 2 tours d'occupation.** Tour 1 : le hub
   d'origine est libéré, le hub destination est marqué occupé, le drone est
   « en transit ». Tour 2 : le drone arrive. Conséquence : un hub restreint
   cap-1 a un débit réel de **0,5 drone/tour**.
3. Donc **une seule lane restreinte ne peut pas alimenter un flux de 1
   drone/tour** : il faut **au moins 2 lanes en parallèle**, et le débit
   agrégé vaut `L / 2` drones/tour pour `L` lanes.
4. **Ordre de passage.** `Simulation.sort_step` trie les drones en cours par
   `(0, reste, id)` (le plus avancé d'abord) et les drones encore sur `start`
   par `(1, -reste, id)` → **le chemin le plus long part le premier**.

---

## 5. Pourquoi 61 tours : 3 causes

### Cause 1 — chemins hétérogènes (principale)

`Planner._penalty` ajoute `usage // capacity` au coût des hubs. Plus un hub est
déjà utilisé, plus il devient cher, donc les drones suivants sont envoyés dans
des détours (`maze_loop*`, `oh2/3/5/6`, `fh1/2/3`, `priority_trap1`). Les
chemins s'allongent de 16 à 24 hubs.

Effet pervers : les détours traversent `g2, g3, maze_loop1..3, m2, m3, fh1` —
une chaîne cap-1 **commune** avec les drones suivants. Le premier drone ralentit
donc tous les suivants, et `gate_hell1` reste occupé 41 tours.

### Cause 2 — lanes mal appariées à leurs préfixes

Le plan utilise les 3 lanes (`c1..3`, `c4..6`, `c7..9`) mais chacune est
alimentée par un préfixe de longueur différente :

| lane | drones | préfixe |
|---|---|---|
| `c1..c3` | 9 | direct `ta1, ta2, m1` |
| `c7..c9` | 9 | `g2, tb1, tb2, m1` |
| `c4..c6` | 7 | `g2, g3, maze_loop1..3, m2, m3, fh1` (long) |

Capacité : 3 lanes = 1,5 drone/tour, largement suffisant. Le problème n'est pas
la capacité mais la **cadence** : les 7 drones de `c4..c6` arrivent ensemble
(occupation continue de 14 tours = 7 × 2), puis les autres par paquets. Résultat :
31 tours d'étalement sur la chaîne finale au lieu de 24, soit ~6 tours de bulles.

### Cause 3 — ordre de départ inversé

`sort_step` fait partir le chemin le plus long en premier (D1 = 24 hubs). Les
5 premiers départs sont les 5 trajets les plus lents (24, 23, 22, 22, 21). Ils
saturent l'entonnoir pendant que les trajets de 16 hubs attendent sur `start`.
Le premier arrivé est D7 (30 tours) alors que son trajet ne fait que 19 tours.

---

## 6. Ce qui donne 43 tours (mesuré)

Tous les drones prennent le **même squelette de 16 hubs**, et alternent entre
les deux lanes restreintes de longueur égale :

```
préfixe  = start, gate_hell1, maze_trap_a1, maze_trap_a2, micro_gate1
lane A   = overflow_hell1, conv_restricted1, conv_restricted2, conv_restricted3
lane B   = overflow_hell4, conv_restricted7, conv_restricted8, conv_restricted9
suffixe  = final_merge, final_torture1..5, impossible_goal

drone i → préfixe + (lane A si i pair sinon lane B) + suffixe
```

Chaque lane reçoit 1 drone tous les 2 tours, ce qui correspond exactement à son
occupation de 2 tours par drone → **zéro attente**.

Vérification :

```
turns = 43
arrivées = 19, 20, 21, ..., 43        (delta = 0 pour les 25 drones)
gate_hell1 : occupé tours 1..25, puis vide → 0 tour inoccupé pendant le flux
```

Points à noter :

- `final_merge` (cap 5), la chaîne `final_torture` (cap 1) et
  `micro_gate1` (cap 1) ne sont **pas** limitants : 1 drone/tour suffit.
- La 3ᵉ lane (`c4..c6`) n'est **pas** utilisée : elle n'est alimentée que par des
  préfixes longs (20–22 hubs). Ajouter de la capacité au prix de
  l'hétérogénéité des longueurs est perdant ici.
- Avec des longueurs égales, `sort_step` devient équivalent à l'ordre des `id` →
  FIFO. **Aucune modification de `sort_step` n'est nécessaire** si les chemins
  sont homogènes.

---

## 7. Algorithme cible (étapes)

### Étape 1 — plus court chemin de référence par drone
Dijkstra depuis le but pour obtenir `d(v)` = coût restant (coût d'entrée :
1, ou 2 si zone restreinte). `d(start)` donne la longueur minimale `Lmin`.

### Étape 2 — k plus courts chemins bornés
Générer les chemins de longueur `≤ Lmin + 1` (Yen, ou Dijkstra avec pénalité sur
les **arcs déjà pris par le chemin précédent**). Jeter tout ce qui dépasse : un
détour ne doit jamais dépasser +1, sinon le ou les drones concernés deviennent
la queue du pipeline.

### Étape 3 — identifier les lanes parallèles
Deux chemins forment des lanes distinctes s'ils ne partagent **aucun hub** entre
leur point de divergence et leur point de convergence (ici : divergence après
`micro_gate1`, convergence à `final_merge`). Compter `L` lanes ; si une lane
contient `r` hubs restreints cap-1, son débit est `1/2`. Condition de
non-étranglement : `Σ débits_lanes ≥ débit_amont`.

### Étape 4 — affectation round-robin
Répartir les drones cycliquement sur les lanes retenues, en gardant le même
préfixe et le même suffixe pour tous (`|chemin|` identique). Ici : 13 drones sur
A, 12 sur B.

### Étape 5 — ordre de départ
Rien à changer : longueurs égales ⇒ départ dans l'ordre des `id`.
(À défaut, trier les départs par longueur **croissante** pour que le dernier
départ ait le trajet le plus court.)

### Étape 6 — vérifier
Les 4 métriques qui prouvent l'optimum :

1. `turns == borne inférieure` ;
2. arrivées consécutives `Lmin+id-1` (aucun trou) ;
3. hubs du goulot occupés sans interruption pendant le flux ;
4. aucun drone ne stationne plus d'un tour sur un hub cap-1.

### Étape 7 (option rigoureuse, si besoin de garantie sur tout map)
**Flot max sur graphe déplié dans le temps** : un nœud `(hub, tour)`, capacité
`max_drone` par nœud, arc `(u,t) → (v,t+c)` avec `c = 2` si `v` est restreint
sinon `1`. On augmente le flot drone par drone en temps d'arrivée croissant ;
le premier instant où les 25 drones atteignent le but est le makespan minimal.
Complexité `O(T·E)` avec `T ≈ borne inférieure`. C'est la seule méthode qui
donne l'optimum garanti sans heuristique, mais elle est inutile si les étapes
1–4 suffisent (c'est le cas ici).

---

## 8. Pièges à éviter

- **Pénaliser l'usage absolu d'un hub** (`usage // capacity`) : fabrique des
  détours et allonge les chemins. Pénaliser l'**écart au plus court**.
- **Faire partir le chemin le plus long en premier** : il devient la tête de
  l'entonnoir et impose son temps de trajet à tous.
- **Empiler tous les drones sur une seule lane restreinte** : débit 0,5/tour →
  67 tours (mesuré).
- **Ajouter des lanes par des préfixes différents** : la capacité gagne, mais la
  cadence se désynchronise.
- **Optimiser la somme des mouvements** (`min_moves`) : ce n'est pas l'objectif.
  449 mouvements minimaux donnent 61 tours ; le plan optimal n'est pas celui qui
  minimise la somme.
- **Toucher `sort_step` en premier** : inutile une fois les chemins homogènes.

---

## 9. Plan d'implémentation (non appliqué)

| fichier | changement | taille estimée |
|---|---|---|
| `planner.py` | remplacer la pénalité additive par une pénalité d'écart ; générer k chemins de longueur `≤ Lmin+1` ; regrouper par lane et distribuer en round-robin | ~40–60 lignes |
| `planner.py` | détection de lanes : divergence/convergence + hubs disjoints | ~20 lignes |
| *(option)* | borne inférieure calculée (`cap du goulot + trajet`) pour journaliser l'écart | ~10 lignes |

Garde-fous avant de valider :

1. `turns == 43` sur ce map ;
2. non-régression sur les autres maps (`maps/` complet) : comparer `turns`
   avant/après, aucune augmentation tolérée ;
3. `uv run python3 -m main maps/challenger/01_the_impossible_dream.txt`
   doit toujours produire une sortie valide (tous les drones arrivent).

---

## 10. Reproduction de la mesure

Les scripts de mesure étaient temporaires et ont été supprimés. Pour rejouer
l'expérience, construire les chemins à la main (aucune modification du projet) :

```python
from parser import parse_file
from simulation import Simulation

cfg = parse_file("maps/challenger/01_the_impossible_dream.txt")
h, c, n = cfg._hubs, cfg._connection, cfg._nb_drone
for x in h.values():
    x.init_occupancy()

P = ["start", "gate_hell1", "maze_trap_a1", "maze_trap_a2", "micro_gate1"]
A = ["overflow_hell1"] + [f"conv_restricted{i}" for i in (1, 2, 3)]
B = ["overflow_hell4"] + [f"conv_restricted{i}" for i in (7, 8, 9)]
S = ["final_merge"] + [f"final_torture{i}" for i in range(1, 6)] + ["impossible_goal"]

paths = [[h[x] for x in P + (A if i % 2 == 0 else B) + S] for i in range(n)]
sim = Simulation(paths, c)
while any(not d._is_arrived for d in sim._drones):
    sim.move_by_turn()
print(sim._count_turn)   # 43
```

