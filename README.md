# automata_extensions

Extension pédagogique de la bibliothèque Python
[`automata-lib`](https://pypi.org/project/automata-lib/) **9.2.0**
(projet L2 Informatique, 2026). La bibliothèque d'origine n'est **jamais
modifiée** : les algorithmes sont ajoutés par héritage multiple et mixins.

Le paquet couvre les automates finis (DFA, NFA, GNFA) : accessibilité,
émondage, minimisation, déterminisation, opérations sur les langages,
expressions régulières (dérivées de Brzozowski, construction de Thompson,
élimination d'états, lemme d'Arden), grammaires régulières, monoïde
syntaxique, exports DOT / SVG / TikZ et animation HTML. Les 62 algorithmes
du sujet sont implémentés et testés.

## Installation

`automata-lib` 9.2.0 demande un Python récent (testé avec **Python 3.12**) :
elle n'est pas installable avec Python 3.8.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
```

Sous Linux ou macOS : `python3 -m venv .venv`, puis
`source .venv/bin/activate`.

**Visualisation (facultatif).** `dot()`, `tikz()`, `latex()` et `animate()`
n'ont besoin de rien. Pour `graph()`, `svg()`, `png()` et `pdf()` il faut
le paquet Python `graphviz` et le programme Graphviz :

```powershell
python -m pip install graphviz
winget install Graphviz.Graphviz
dot -V
```

Si `dot -V` ne répond pas, ajoute le dossier `bin` de Graphviz au `PATH`.

## Démarrage rapide

```python
from automata_extensions.fa import ExtendedDFA, ExtendedNFA

# DFA sur {a, b} : le nombre de a est un multiple de 3
d = ExtendedDFA(
    states={"0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "0"},
        "1": {"a": "2", "b": "1"},
        "2": {"a": "0", "b": "2"},
    },
    initial_state="0",
    final_states={"0"},
)

d.accepts("aaa")                     # True
d.accepts("aa")                      # False
sorted(d.accessible_states())        # ['0', '1', '2']
d.is_trim()                          # True
d.execution_trace("aab")             # [('0','a','1'), ('1','a','2'), ('2','b','2')]
d.to_regex()                         # '(b*|b*ab*a((b|ab*ab*a))*ab*)'
d.to_regex_arden()                   # 'b*(ab*a((ab*ab*a|b))*ab*|())'
d.to_regex_optimum()                 # '(b|ab*ab*a)*'
d.derivation_tree("aaa").sequence()  # '0 => a1 => aa2 => aaa0 => aaa'
len(d.syntactic_monoid())            # 3
```

Les méthodes ne modifient jamais l'automate : elles renvoient un nouvel
objet, ce qui permet de les chaîner.

```python
d.trim().minimize().to_regex()
d.reverse().determinize().minimize()
```

Un NFA avec une ε-transition (le symbole vide est la chaîne vide) :

```python
n = ExtendedNFA(
    states={"p", "q", "r"},
    input_symbols={"a", "b"},
    transitions={
        "p": {"a": {"p", "q"}, "": {"r"}},
        "q": {"b": {"q"}},
        "r": {"a": {"r"}},
    },
    initial_state="p",
    final_states={"q", "r"},
)

sorted(n.epsilon_closure("p"))       # ['p', 'r']
len(n.determinize().states)          # 4
n.remove_epsilon_transitions()       # NFA équivalent sans ε-transition
n.execution_trace("ab")              # ensembles d'états actifs à chaque pas
```

Expressions régulières et grammaires :

```python
from automata_extensions.regex import parse_regex

nfa = ExtendedNFA.from_regex("(a|b)*a", input_symbols={"a", "b"})
nfa.accepts_input("aba")                       # True
str(parse_regex("ab*").derivative("a"))        # 'b*'
parse_regex("(a|b)*a").matches("bba")          # True

print(d.to_grammar())
# 0 -> a1 | b0 | ε
# 1 -> a2 | b1
# 2 -> a0 | b2

ExtendedNFA.from_grammar_string("S -> aS | b").accepts_input("aab")  # True
```

Opérations sur les langages (les opérateurs `&`, `|`, `-`, `^`, `~` de
la bibliothèque utilisent ces méthodes) :

```python
e = ExtendedDFA(
    states={"e", "o"},
    input_symbols={"a", "b"},
    transitions={"e": {"a": "e", "b": "o"}, "o": {"a": "o", "b": "e"}},
    initial_state="e",
    final_states={"e"},
)
d.intersection(e)        # ou d & e : produit synchronisé, DFA complet
d.union(e, minify=True)  # ou d | e : puis minimisation
d.is_included_in(e)      # False
d.complement()           # ou ~d
d.concatenation(e)       # NFA (ε-transitions)
d.kleene_star()          # NFA
```

Exports :

```python
print(d.dot())                   # source Graphviz, texte pur
print(d.tikz())                  # code TikZ (bibliothèque automata)
d.svg(filename="d.svg")          # nécessite Graphviz
open("animation.html", "w", encoding="utf-8").write(d.animate("aaabb"))
```

## Architecture

```text
automata_extensions/
  __init__.py     applique patch_cached_method, puis importe les sous-paquets
  algebra/        NerodeClass, TransformationMonoid
  fa/
    base.py       ExtendedFA : copy(), input_parameters
    dfa.py nfa.py gnfa.py     ExtendedDFA, ExtendedNFA, ExtendedGNFA
    fa_mixins/    18 mixins pour DFA, NFA et GNFA
    dfa_mixins/   14 mixins propres aux DFA
    nfa_mixins/   7 mixins propres aux NFA
  grammar/        Grammar, DerivationStep
  regex/          Regex (arbre), parse_regex, equations, algebra
  pda/ tm/        squelettes (hors périmètre)
  utils/          patches, ordering, construction, regex_text
tests/            pytest
docs/             make_schemas.py, schemas/, animation_example.html
```

```python
class ExtendedFA(AccessibilityMixin, ..., FA): ...
class ExtendedDFA(CompletenessMixin, ..., ExtendedFA, DFA): ...
class ExtendedNFA(DeterminizationMixin, ..., ExtendedFA, NFA): ...
class ExtendedGNFA(ExtendedFA, GNFA): ...
```

Règles suivies :

- **`automata-lib` n'est jamais modifiée** ; un correctif de la dépendance
  `cached_method` est appliqué à l'import (`utils/patches.py`).
- **Immuabilité** : aucune méthode ne modifie `self`.
- **Mixins** sans `__init__` et sans état (`__slots__ = ()`), placés avant
  la classe de la bibliothèque dans l'héritage : l'ordre fixe la priorité.
- **Nommage** : calculs (`trim`, `complete`), prédicats (`is_trim`),
  conversions (`to_regex`, `to_grammar`). Les suffixes `_graph` et `_word`
  évitent d'écraser `predecessors`, `successors`, `left_quotient` et
  `right_quotient` de la bibliothèque.
- **Docstrings** structurées : description, paramètres, résultat,
  complexité, références.

### Méthodes de la bibliothèque remplacées

| Méthode | Classe | Comportement |
| --- | --- | --- |
| `complement` | DFA | complète d'abord ; `retain_names=False`, `minify=False` |
| `union`, `intersection`, `difference` | DFA | produit ; options `retain_names` et `minify` (mots-clés seuls) ; résultat complet |
| `union`, `kleene_star` | NFA | ε-transitions ; renvoient un NFA |
| `reverse` | NFA | mêmes résultats, avec un état initial `init` |
| `from_regex` | NFA | construction de Thompson ; délègue à la bibliothèque pour `&`, `.`, `^`, `{`, `}` |
| `eliminate_lambda` | NFA | délègue à `remove_epsilon_transitions` |
| `copy`, `input_parameters` | toutes | collecte les `__slots__` de toute la hiérarchie |
| `to_regex` | GNFA | on garde celle de la bibliothèque |

## Les 62 algorithmes

Notations : Q nombre d'états, E nombre de transitions, S taille de
l'alphabet, w longueur du mot. « Pire cas » : la borne est atteinte sur des
automates particuliers.

### Niveau 1

| N° | Algorithme | Méthodes | Principe | Complexité |
| --- | --- | --- | --- | --- |
| 1 | Parcours en profondeur | `dfs(start=None, recursive=False)` | pile explicite ou récursion, voisins triés | O(Q+E) |
| 2 | Parcours en largeur | `bfs(start=None)` | file | O(Q+E) |
| 3 | États accessibles | `accessible_states()` | parcours depuis l'état initial | O(Q+E) |
| 4 | Test d'accessibilité | `is_accessible(q)` | appartenance | O(Q+E) |
| 5 | États coaccessibles | `coaccessible_states()` | parcours des prédécesseurs depuis les finaux | O(Q+E) |
| 6 | Test de coaccessibilité | `is_coaccessible(q)` | appartenance | O(Q+E) |
| 7 | États utiles | `useful_states()` | accessibles ∩ coaccessibles | O(Q+E) |
| 8 | Émondage | `trim()` | sous-automate induit par les états utiles | O(Q+E) |
| 9 | Test émondé | `is_trim()` | tous les états sont utiles | O(Q+E) |
| 10 | Composantes fortement connexes | `strongly_connected_components()`, `is_strongly_connected()` | Tarjan itératif | O(Q+E) |
| 11 | Détection de cycle | `has_cycle()` | arête de retour dans un parcours en profondeur | O(Q+E) |
| 12 | Cycle depuis un état | `has_cycle_from(q)` | même parcours, restreint à q | O(Q+E) |
| 13 | Langage vide | `is_empty()` | aucun état accessible n'est final | O(Q+E) |
| 14 | Langage infini | `is_finite()` | cycle utile qui lit au moins un symbole | O(Q+E) |
| 15 | Reconnaissance d'un mot | `accepts(word)` | simulation | O(w) pour un DFA |
| 16 | Trace d'exécution | `execution_trace(word)` | triplets (état, symbole, état) pour un DFA, ensembles d'états pour un NFA | O(w) DFA |
| 17 | États atteignables depuis q | `reachable_states(q)` | parcours depuis q | O(Q+E) |
| 18 | Prédécesseurs | `predecessors_graph(q)`, `successors_graph(q)` | graphe des transitions | O(Q+E) |
| 19 | Sous-automate induit | `induced_subautomaton(states)` | restriction des transitions | O(Q+E) |
| 20 | Test complet | `is_complete()` | une transition par état et par symbole | O(Q·S) |
| 21 | Complétion | `complete(sink="sink")` | ajout d'un état puits | O(Q·S) |
| 22 | Complément | `complement(retain_names=False, minify=False)` | compléter, puis échanger finals et non-finals | O(Q·S) |
| 23 | Produit cartésien | `product(other, is_final=None)` | couples accessibles, construction paresseuse | O(Q1·Q2·S) |
| 24 | Inclusion | `is_included_in(other)` | L1 ∩ complément de L2 est vide | O(Q1·Q2·S) |
| 25 | Égalité de langages | `is_equivalent(other)` | double inclusion | O(Q1·Q2·S) |
| 26 | Isomorphisme | `is_isomorphic_to(other)` | parcours simultané qui construit une bijection | O(Q·S) |
| 27 | Préfixe-clos | `is_prefix_closed()` | tous les états utiles sont finaux | O(Q+E) |
| 28 | Plus grand sous-langage préfixe-clos | `prefix_closed_sublanguage()` | états finaux atteints par des finaux | O(Q+E) |
| 29 | États distinguables | `distinguishable_states()`, `pair_table()`, `pair_table_str()`, `print_pair_table()` | remplissage de table par rondes | O(Q^4·S) pire cas |
| 30 | Classes d'équivalence des états | `equivalence_classes()` | paires non marquées | O(Q^4·S) pire cas |
| 31 | Test minimal | `is_minimal()` | accessible, classes réduites à un état | O(Q^4·S) pire cas |
| 32 | Minimisation | `minimize(keep_original_names=False)` | fusion des états équivalents | O(Q^4·S) pire cas |
| 33 | Test déterministe | `is_deterministic()` | ni ε-transition ni double transition | O(E) |
| 34 | ε-fermeture | `epsilon_closure(q)`, `epsilon_closure_of_set(S)` | parcours des ε-transitions | O(Q+E) |
| 35 | Déterminisation | `determinize()`, `to_dfa()` | sous-ensembles accessibles | O(2^Q·S·(Q+E)) pire cas |
| 36 | Reverse | `reverse()` | transitions inversées, nouvel état initial | O(Q+E) |
| 37 | Suppression des ε-transitions | `remove_epsilon_transitions()`, `eliminate_lambda()` | propagation par les ε-fermetures | O(Q^2·S) |
| 38 | Langage universel | `is_universal()` | le complément est vide | O(Q·S) |
| 39 | Élimination d'états | `to_regex(order=None)` | automate normalisé, états éliminés un à un | O(Q^3) opérations sur expressions |
| 40 | Export DOT | `dot()` | texte pur | O(Q log Q + E log E) |
| 41 | Export SVG, PDF, TikZ | `svg()`, `png()`, `pdf()`, `tikz()`, `latex()`, `graph()` | Graphviz ; TikZ écrit en Python | disposition Graphviz |

### Niveau 2

| N° | Algorithme | Méthodes | Principe | Complexité |
| --- | --- | --- | --- | --- |
| 42 | Union | `union(other)` | DFA : produit ; NFA : nouvel état initial et ε | O(Q1·Q2·S) DFA, O(Q+E) NFA |
| 43 | Intersection | `intersection(other)` | produit, finaux conjoints | O(Q1·Q2·S) |
| 44 | Différence | `difference(other)` | intersection avec le complément | O(Q1·Q2·S) |
| 45 | Concaténation | `concatenation(other)` | ε entre les finaux de l'un et l'initial de l'autre | O(Q+E) |
| 46 | Étoile de Kleene | `kleene_star()` | nouvel état initial et final, ε de retour | O(Q+E) |
| 47 | Quotient à gauche | `left_quotient_word(word)` | on lit le mot, l'état atteint devient initial | O(w+Q·S) DFA |
| 48 | Quotient à droite | `right_quotient_word(word)` | quotient à gauche de l'automate renversé | O(Q+E) plus le quotient |
| 49 | Dérivées de Brzozowski | `Regex.derivative(symbol)`, `derivative_word`, `matches`, `to_dfa`, `parse_regex` | récurrence sur l'arbre de l'expression | O(taille de l'expression) |
| 50 | Automate de Brzozowski | `brzozowski_minimize()` | renverser et déterminiser deux fois | O(2^Q) pire cas |
| 51 | Regex vers NFA | `ExtendedNFA.from_regex(regex)` | construction de Thompson | O(taille de l'expression) |
| 52 | NFA vers DFA | `determinize()` | identique à l'item 35 | O(2^Q·S·(Q+E)) pire cas |
| 53 | DFA vers regex par élimination | `to_regex(order=None)` | élimination d'états | O(Q^3) opérations sur expressions |
| 54 | DFA vers regex par Arden | `to_regex_arden(order=None)` | système d'équations résolu par le lemme d'Arden | O(Q^3) opérations sur expressions |

### Niveau 3

| N° | Algorithme | Méthodes | Principe | Complexité |
| --- | --- | --- | --- | --- |
| 55 | Automate et grammaire régulière | `to_grammar()`, `ExtendedNFA.from_grammar(g)`, `from_grammar_string(text)` | états et variables, transitions et productions | O(Q+E) |
| 56 | Arbres de dérivation | `derivation_tree(word)`, `Grammar`, `DerivationStep` | recherche en largeur de la dérivation la plus courte | O(E·(w+1)) |
| 57 | Lemme d'Arden | `arden(a, b)` | X = aX ∪ b a pour solution a*b | O(taille des expressions) |
| 58 | Systèmes d'équations | `equation_system(order)`, `EquationSystem.solve()` | élimination avant, puis substitution arrière | O(Q^3) opérations sur expressions |
| 59 | Classes de Myhill-Nerode | `myhill_nerode_classes()` | un mot le plus court par quotient du langage | O(Q^4·S) pire cas |
| 60 | Automate résiduel | `residual_automaton()` | états = quotients à gauche, nommés q0, q1... | O(Q^4·S) pire cas |
| 61 | Morphismes | `is_morphism_to(other, state_map, strict=False)`, `quotient_by(state_map)`, `project(symbol_map)` | fusion d'états, projection des symboles | O(Q+E) |
| 62 | Monoïde syntaxique | `syntactic_monoid()`, `transition_monoid()` | transformations des états induites par les mots | O(M·S·Q) pour M éléments |

### Au-delà des 62

| Méthode | Rôle |
| --- | --- |
| `to_regex_optimum(max_orders=120)`, `to_regex_arden_optimum(max_orders=120)` | essaient plusieurs ordres d'élimination sur des arbres simplifiés et gardent l'expression la plus courte (sans garantie de minimalité globale) |
| `animate(word)` | page HTML autonome qui anime la lecture d'un mot par un DFA |

## Schémas

Les schémas sont générés par `python docs/make_schemas.py` (Graphviz
requis). Les sources `.dot` sont écrites à côté des `.svg`.

**Automate `d`** (nombre de `a` multiple de 3) :

![Automate d](docs/schemas/d.svg)

**NFA `n` avec une ε-transition** (symbole vide noté ε) :

![NFA n](docs/schemas/n.svg)

**Émondage** : `q3` est inaccessible et `q4` n'atteint aucun état final.

![Avant l'émondage](docs/schemas/partial_before.svg)
![Après l'émondage](docs/schemas/partial_after.svg)

**Minimisation** : un automate à 4 états du langage « nombre pair de `a` »
devient un automate à 2 états.

![Avant la minimisation](docs/schemas/even4_before.svg)
![Après la minimisation](docs/schemas/even4_after.svg)

**Déterminisation** de `n` (les états sont des ensembles d'états) :

![Déterminisation de n](docs/schemas/n_determinized.svg)

**Construction de Thompson** de `(a|b)*a` :

![Thompson](docs/schemas/thompson.svg)

**Intersection** de `d` et de l'automate « nombre pair de `b` » :

![Produit](docs/schemas/product.svg)

**Miroir** de l'automate des mots qui se terminent par `ab` :

![Miroir](docs/schemas/reverse.svg)

## Animation

`docs/animation_example.html` est une page autonome (aucune ressource
externe) qui anime la lecture du mot `aaabb` par l'automate `d`. Les
boutons Reset, Back, Step et Play avancent d'une transition, la transition
suivie et l'état courant sont mis en évidence, et le verdict s'affiche à la
fin. `animate(word)` fonctionne pour les DFA ; pour un automate partiel, la
page signale l'absence de transition.

## Choix et limites

- **Automates partiels.** Les opérations qui l'exigent (complément,
  minimisation, classes de Myhill-Nerode...) complètent d'abord
  l'automate ; un état `sink` peut alors apparaître dans les résultats.
- **Résultats complets.** `union`, `intersection` et `difference` des DFA
  renvoient des DFA complets, car la bibliothèque rappelle ces méthodes en
  interne.
- **Isomorphisme.** `is_isomorphic_to` compare les parties accessibles des
  deux DFA ; des alphabets différents donnent `False`.
- **Expressions régulières.** Les chaînes de `to_regex` et de
  `to_regex_arden` sont volontairement verbeuses (une union est toujours
  entre parenthèses, ε s'écrit `()` et le langage vide `∅`). Les deux
  valeurs de la documentation de référence sont reproduites exactement pour
  l'automate `d` ; pour les autres automates, les tests vérifient
  l'équivalence des langages.
- **`from_regex`.** Les opérateurs de `automata-lib` que la construction de
  Thompson ne traduit pas (`&`, `.`, `^`, `{`, `}`) sont délégués à la
  bibliothèque.
- **Grammaires.** Seules les grammaires linéaires à droite (régulières)
  sont converties en automates et dérivées. La documentation de référence
  indique `False` pour `S -> aS | b` sur le mot `aab` ; cette grammaire
  engendre pourtant `a*b`, et l'implémentation répond `True`.
- **GNFA.** Les algorithmes génériques fonctionnent ; `to_regex` reste celui
  de la bibliothèque et `to_regex_arden`, `equation_system` et les variantes
  « optimum » ne sont pas disponibles.
- **Quotient droit.** `right_quotient_word` renvoie un NFA ; le quotient
  gauche d'un DFA renvoie un DFA.
- **Squelettes.** `pda/` et `tm/` sont vides : les automates à pile et les
  machines de Turing sont hors du périmètre.

## Tests

```powershell
python -m pytest
```

Plusieurs centaines de tests, écrits avec des résultats calculables à la
main : cas nominal, automate vide, automate à un état, états inaccessibles,
états puits, plusieurs composantes. Les exemples de la documentation de
référence sont repris tels quels.

## Références

- Hopcroft, Motwani, Ullman. *Introduction to Automata Theory, Languages,
  and Computation.*
- Brzozowski, J. A. (1962). Canonical regular expressions and minimal state
  graphs for definite events.
- Brzozowski, J. A. (1964). Derivatives of regular expressions.
- Tarjan, R. E. (1972). Depth-first search and linear graph algorithms.
- Arden, D. N. (1961). Delayed-logic and finite-state machines.
- Thompson, K. (1968). Regular expression search algorithm.
- Pin, J.-E. *Mathematical Foundations of Automata Theory.*
