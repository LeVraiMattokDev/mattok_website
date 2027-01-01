# matt0k

Site perso de **Mathys** (matt0k), en français et en anglais. Direction claire : fond papier froid, barre cobalt, nom en grand.

Le site est statique. Une fois généré, on peut servir le dossier tel quel.

## Lancer

```bash
python3 tools/build.py
python3 -m http.server 8080
```

Puis ouvrir http://localhost:8080

## Où modifier quoi

| Quoi | Où |
| --- | --- |
| Textes, projets, stack, parcours, contact | `content/site.json` |
| Mise en page et couleurs | `styles.css` |
| Horloge et copie du mail | `script.js` |
| Image de partage | `tools/og.html`, puis la capture 1200×630 |

Après une modification de `content/site.json` :

```bash
python3 tools/build.py
```

Les pages générées (`index.html`, `en/`, `projets/`, `404.html`, `sitemap.xml`, `llms.txt`) sont versionnées, pour que l’hébergement n’ait pas besoin de Python.

## Pages

- `/` et `/en/`
- `/projets/<nom>/` et `/en/projects/<nom>/`
- `/projets/kozmo/` reste en ligne, marqué comme arrêté

## Héberger

Servir la racine du dépôt. Les liens internes sont relatifs, donc le site marche aussi dans un sous-dossier. Les balises canoniques et l’image de partage pointent vers `https://mattok.ch`.

Pour les pages inconnues, renvoyer `404.html`. Exemple Nginx : `error_page 404 /404.html;`
