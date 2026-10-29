=> main.py :
from argparse import ArgumentParser, Namespace
--------------------------------------------------------------------

1 - TypeError : cannot unpack non-iterable StartHub object

=> vizualization.py : `convertion()`, line 29

La methode `Visual.convertion()` attend que `hubs.values()` contient des tuples `(x, y)`,
mais reçoit des objets `StartHub` (et `EndHub`, `Hub`) issus de `config._hubs`.

Dans main.py : line 56 :
  Visual(config._hubs, simulation._simul_connection, historique).run()

Le dictionnaire `config._hubs` contient des instances Hub/StartHub/EndHub,
alors que convertion() essaie d'iterer dessus comme s'il s'agissait de coordonnees pures :
  lx = [x for x, y in hubs.values()]  ---- echec

Flux :
1. make run
2. main.py parse la carte, créé un Planner et une Simulation
3. Puis tente de créer Visual(config._hubs, ...)
4. Dans Visual.run(), convertion() extrait x, y depuis hubs.values()
5. ---- echec car StartHub n'est pas unpackable en (x, y)

Correction :
Modifier la methode `convertion()` dans vizualization.py pour extraire les coordonnées
via l'attribut `_coordonate` de chaque objet hub, au lieu d'essayer de les unpack directement.

########################## Old #########################

  lx = [x for x, y in hubs.values()]
  ly = [y for x, y in hubs.values()]

########################## New #########################

  lx = [h._coordonate[0] for h in hubs.values()]
  ly = [h._coordonate[1] for h in hubs.values()]


--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


2 - ZeroDivisionError

=> vizualization.py, `convertion()` : line 36

La carte `01_linear_path.txt` a tous les hubs sur y=0, donc `min_y == max_y`,
ce qui provoque une division par zéro dans `echelle_y = (height - 2 * marging) / (max_y - min_y)`.

Le code ne vérifiait que les erreurs pour `min_x == max_x`, pas `min_y == max_y`.


Correction :
Ajouter la vérification `if min_y == max_y: raise Exception("Can't draw a visual")`
meme endroit que le contrôle existant pour `min_x`.

########################## Old #########################

  min_x, max_x = min(lx), max(lx)
  if min_x == max_x:
      raise Exception("Can't draw a visual")
  min_y, max_y = min(ly), max(ly)
  echelle_y = (height - 2 * marging) / (max_y - min_y)

########################## New #########################

  min_x, max_x = min(lx), max(lx)
  if min_x == max_x:
      raise Exception("Can't draw a visual")
  min_y, max_y = min(ly), max(ly)
  if min_y == max_y:
      raise Exception("Can't draw a visual")
  echelle_y = (height - 2 * marging) / (max_y - min_y)

  ######################################################

  Mais ca devrait toujours marcher meme si les coordonnees se superposent

--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


3 - StartHub non indexable dans to_pixel

=> vizualization.py, methode `to_pixel()`, line 50

Cause : La methode `Visual.to_pixel()` s'attend à recevoir des coordonnées indexables
(tuple), mais reçoit des objets `Hub`/`StartHub` depuis la boucle dans `run()` :
  position[name] = Visual.to_pixel(hub, min_x, min_y, echelle_x, echelle_y, 100)

Flux :
1. test avec des y variés (maps/easy/02_simple_fork.txt)
2. nouvelle erreur : `TypeError: 'StartHub' object is not indexable`
3. se produit dans `to_pixel` quand il essaie `coordonate[0]` sur un objet Hub

Correction : Modifier `to_pixel()` pour qu'il détecte si l'objet a un attribut `_coordonate`
et l'extrait en conséquence.

########################## Old #########################

  px = marging + (coordonate[0] - min_x) * echelle_x
  py = marging + (coordonate[1] - min_y) * echelle_y

########################## New #########################

  if hasattr(coordonate, '_coordonate'):
      x, y = coordonate._coordonate
  else:
      x, y = coordonate
  px = marging + (x - min_x) * echelle_x
  py = marging + (y - min_y) * echelle_y




--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------

4 - Coordonnées identiques : le visiualisation doit quand même fonctionner

=> vizualization.py, méthode `convertion()` : lines 38-46

Lorsqu'il y a des coordonnées identiques (hubs sur la même colonne ou ligne),
le code lève une Exception. Pour les coordonnées en superposition, on peut remplacer les levées d'exception par une mise à l'échelle (ex: par 1).

Correction : Dans `vizualization.py`, modifier la méthode `convertion()` pour utiliser une
mise à l'échelle par défaut de 1 au lieu de lever une exception :

########################## Old #########################

  if min_x == max_x:
      raise Exception("Can't draw a visual")
  ...
  if min_y == max_y:
      raise Exception("Can't draw a visual")

########################## New #########################

  if min_x == max_x:
      echelle_x = 1
  else:
      echelle_x = (width - 2 * marging) / (max_x - min_x)
  ...
  if min_y == max_y:
      echelle_y = 1
  else:
      echelle_y = (height - 2 * marging) / (max_y - min_y)

Cela permet au visualiseur de démarrer même lorsqu'un seul hub est présent ou que
tous les hubs ont les mêmes coordonnées, avec une échelle unitaire par défaut.


--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


5 - La fenêtre s'ouvre plusieurs fois avec un seul `make run`

=> main.py, `Visual(...).run()` : line 56

`Visual.run()` est bloquant (`while not exit`, sortie seulement sur QUIT/Q) et il est
appelé *à l'intérieur* de la boucle de simulation.

Flux :
1. tour 1 : `run()` ouvre la fenêtre et bloque le programme
2. on ferme la fenêtre : le tour 1 se termine, le tour 2 démarre
3. tour 2 : `run()` ouvre une nouvelle fenêtre, etc.

D'où une fenêtre par tour. En plus `run()` repart de `turn = 0` à chaque appel,
alors que `historique` + `turn` sont prévus pour rejouer tout l'historique une seule fois.

Correction : sortir l'appel de la boucle, après la simulation complète.

########################## Old #########################

          while any(not d._is_arrived for d in simulation._drones):
              moves = simulation.move_by_turn()
              ...
              if args.metrics:
                  metric.show()
              elif args.visual:
                  Visual(config._hubs, simulation._simul_connection, historique).run()
              else:
                  print(" ".join(moves))
          print(simulation._count_turn)

########################## New #########################

          while any(not d._is_arrived for d in simulation._drones):
              moves = simulation.move_by_turn()
              ...
              if args.metrics:
                  metric.show()
              elif not args.visual:
                  print(" ".join(moves))
          if args.visual:
              Visual(config._hubs, simulation._simul_connection, historique).run()
          print(simulation._count_turn)



--------------------------------------------------------------------------------
################################################################################
--------------------------------------------------------------------------------


6 - `event` utilisé en dehors de la boucle `for event in pygame.event.get()`

=> vizualization.py, méthode `run()` : line 92

Après la boucle `for event in pygame.event.get():`, le code utilise encore `event`
dans le bloc `if page == "home":`. La variable ne correspond alors qu'au dernier
événement récupéré : si la liste est vide au premier tour => `UnboundLocalError`.

Aussi, le bloc `KEYDOWN` est dupliqué : une fois dans la boucle `for` (lines 85-89)
et une fois après (lines 92-96).

Correction : supprimer le bloc dupliqué après la boucle et garder la gestion
des touches dans la boucle `for`.

########################## Old #########################

          for event in pygame.event.get():
              frame.fill(bg)
              if event.type == pygame.QUIT:
                  exit = True
              if page == "home":
                  if event.type == pygame.KEYDOWN:
                      if event.key == pygame.K_RETURN:
                          page = "simulation"
                          last_change = pygame.time.get_ticks()
                          turn: int = 0
          if page == "home":
              frame.blit(img, rect)
              if event.type == pygame.KEYDOWN:
                  if event.key == pygame.K_RETURN:
                      page = "simulation"
                      last_change = pygame.time.get_ticks()
                      turn: int = 0
                  if event.key == pygame.K_q:
                      exit = True

########################## New #########################

          for event in pygame.event.get():
              frame.fill(bg)
              if event.type == pygame.QUIT:
                  exit = True
              if page == "home":
                  if event.type == pygame.KEYDOWN:
                      if event.key == pygame.K_RETURN:
                          page = "simulation"
                          last_change = pygame.time.get_ticks()
                          turn: int = 0
                      if event.key == pygame.K_q:
                          exit = True
          if page == "home":
              frame.blit(img, rect)
