# Ouvrants du grenier (rig v5)

Données machine : `rig_openings_v5.json`. Les vantaux, poignées et crémones sont parentés à des empties-pivots. Formule porte : `rotation_euler.z += radians(cible − rest_open_deg) × open_sign`.

## Fenêtres

Battants sur gonds, ouverture typique de démonstration à 40°. Crémones à levier (0–90°), qui verrouillent le battant à 0°.

| Pièce | Vantaux | Empty gond | Crémones |
|---|---|---|---|
| Salon | L + R | `EMPTY_Win_Salon_HingeL/R` | levier sur le battant R |
| Cuisine | L + R | `EMPTY_Win_Kitchen_HingeL/R` | levier sur le battant R |
| Salle de bain | L seul | `EMPTY_Win_Bath_HingeL` | levier sur L |

## Portes de chalet (v5)

Planches verticales, trois traverses et écharpes en Z côté gond, clous forgés, vraies pentures noires sur gonds (plus de paumelles nues). Poignées à levier des deux côtés (axe local Y, 0–40°, rappel).

| Porte | Empty gond | Ouverture repos | Sens |
|---|---|---|---|
| Palier → salon (`Entry`) | `EMPTY_Door_Entry_Hinge` | 92° | `open_sign` +1 |
| Cuisine | `EMPTY_Door_Kitchen_Hinge` | voir JSON | — |
| Salle de bain | `EMPTY_Door_Bath_Hinge` | voir JSON | — |
| Escalier (pignon ouest) | `EMPTY_Door_Stairs_Hinge` | fermée en repos | — |

Masse d'un vantail : volume × 450 kg/m³, environ 15–17 kg. Les portes pivotent (démo cuisine à 60° sur la planche v5).
