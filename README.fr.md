# Template — appli Python native pour CardputerZero

[🇬🇧 English](README.md) · 🇫🇷 Français

**Un modèle pour créer, empaqueter et déployer une application Python sur un ordinateur Linux de poche.**

Il couvre tout le parcours, du code source à l'appli installée : code Python, scripts shell, paquet Debian (`.deb`) géré par `apt`, redémarrage du service systemd utilisateur et installation depuis GitHub.

![L'appli d'exemple « Mon App » dans le lanceur de la CardputerZero](docs/screenshot.jpg)

> Projet indépendant, non affilié à M5Stack.

Template de départ pour écrire une **appli Python native** sur la **M5Stack CardputerZero** (Raspberry Pi CM0, Linux) :

- ✅ dessine directement sur l'écran LCD (framebuffer `/dev/fb0`, 320×170) avec Pillow ;
- ✅ lit le clavier interne (evdev brut, sans module supplémentaire) ;
- ✅ a **sa propre icône dans le lanceur APPLaunch**, comme les applis officielles ;
- ✅ est empaquetée en **`.deb`** : le système la reconnaît (`apt install`, `apt remove`, mises à jour par numéro de version) ;
- ✅ s'installe **depuis GitHub en une commande**, sans rien transférer.

**À essayer tout de suite** sur ta CardputerZero (installe l'appli d'exemple). Télécharge le script, lis-le, puis lance-le :
```sh
curl -fsSLO https://raw.githubusercontent.com/JulienBidouille/cz-python-template/main/get.sh
less get.sh
sh get.sh
```
Le script utilise `sudo` pour installer le paquet : vérifie donc d'abord ce qu'il fait. Si tu fais déjà confiance à ce dépôt, la version courte est `curl -fsSL https://raw.githubusercontent.com/JulienBidouille/cz-python-template/main/get.sh | sh`.

> ⚠️ **Limite à connaître** : le paquet est reconnu par **l'OS (dpkg/apt)**, mais **pas par l'AppStore M5Stack**.
> L'AppStore n'affiche que les applis de son registre en ligne. Une appli installée avec ce template n'y apparaît donc pas : elle ne se supprime pas depuis le Store, mais avec `sudo apt remove <APP_ID>`.
> Pour qu'elle apparaisse dans le Store, il faut la publier dans le registre officiel avec l'outil `czdev` de M5Stack (projet *CardputerZero-AppBuilder*). L'appli devient alors publique et doit être validée.

---

## Structure

```
.
├── app.env          ← identité de l'appli (APP_ID, nom, description, auteur) : SEUL fichier à renommer
├── VERSION          ← numéro de version (à incrémenter à chaque mise à jour)
├── src/
│   ├── main.py      ← TON APPLI (point d'entrée)
│   └── cz.py        ← mini-bibliothèque : Screen, Keyboard, App, font(), codes touches
├── assets/
│   └── icon.png     ← icône du lanceur (PNG 64×64 RGBA)
├── docs/            ← images du README
├── build_deb.sh     ← construit dist/<APP_ID>_<VERSION>_all.deb
├── get.sh           ← installation/mise à jour depuis GitHub (curl | sh)
├── dev.sh           ← lance l'appli depuis les sources, pour développer
├── .gitattributes   ← force les fins de ligne Unix (indispensable si tu édites sous Windows)
└── .gitignore
```

### Où atterrissent les fichiers sur la Cardputer

| Chemin | Contenu |
|---|---|
| `/usr/share/APPLaunch/bin/<APP_ID>` | petit script de lancement (le `Exec=` du `.desktop`) |
| `/usr/share/APPLaunch/share/<APP_ID>/` | tout `src/` + `assets/` |
| `/usr/share/APPLaunch/applications/<APP_ID>.desktop` | fiche lue par le lanceur (générée depuis `app.env`) |
| `/usr/share/APPLaunch/share/images/<APP_ID>.png` | icône affichée dans le lanceur |

---

## Démarrage rapide

1. Clique sur **Use this template** pour créer ton propre dépôt.
2. **Éditer `app.env`** :
   ```sh
   APP_ID=meteo            # minuscules, chiffres, tirets
   APP_NAME="Météo"
   APP_DESC="Petite station météo"
   MAINTAINER="You"
   ```
3. **Remplacer `assets/icon.png`** par ton icône (PNG 64×64, fond transparent conseillé).
4. **Écrire ton appli** dans `src/main.py`. Tu peux ajouter d'autres fichiers `.py` ou des ressources dans `src/` et `assets/`.
5. **Mettre ton dépôt** dans `get.sh` : `REPO="ton-user/ton-repo"`.

---

## Écrire l'appli

`src/main.py` hérite de `cz.App` : tu surcharges deux méthodes.

```python
import cz
from PIL import Image, ImageDraw

class MyApp(cz.App):
    def draw(self):                  # renvoie une image 320x170
        img = Image.new("RGB", (cz.W, cz.H), (0, 0, 0))
        ImageDraw.Draw(img).text((10, 10), "Salut !", font=cz.font(20), fill="white")
        return img

    def on_key(self, code):          # False = quitter (retour au lanceur)
        return code not in cz.BACK_KEYS

MyApp().run()
```

- `draw()` est rappelée après chaque touche, et au moins toutes les `fps_timeout` secondes (1 s par défaut) pour les écrans qui bougent seuls.
- Touches prêtes à l'emploi : `cz.UP_KEYS`, `DOWN_KEYS`, `LEFT_KEYS`, `RIGHT_KEYS`, `OK_KEYS`, `BACK_KEYS`. Les flèches sont aussi accessibles via `;` `.` `,` `/`.
- À la sortie, `cz.App` libère le clavier et efface l'écran. Le lanceur reprend la main grâce à `Sysplause=true` dans le `.desktop`.
- **Aperçu sans Cardputer** (sur PC avec Pillow et numpy, Windows compris) :
  ```sh
  pip install pillow numpy
  python src/main.py --screenshot apercu.png
  ```

### Développer en direct sur la Cardputer (SSH)

```sh
git clone https://github.com/ton-user/ton-repo && cd ton-repo
sh dev.sh
```
`dev.sh` met le lanceur en pause, lance `src/main.py`, puis relance le lanceur quand tu quittes (Échap).

---

## Construire et installer le paquet

Sur la Cardputer :
```sh
sh build_deb.sh
sudo apt install ./dist/<APP_ID>_<VERSION>_all.deb
systemctl --user restart APPLaunch        # pour que l'icône apparaisse
```

## Installer depuis GitHub (sans rien transférer)

Le dépôt doit être **public**. Sur la Cardputer :
```sh
curl -fsSL https://raw.githubusercontent.com/ton-user/ton-repo/main/get.sh | sh
```
`get.sh` télécharge le dépôt, construit le `.deb`, l'installe avec `apt` (dépendances incluses) et relance le lanceur.

**Mise à jour** : incrémente `VERSION`, pousse sur GitHub, puis relance la même commande.

## Désinstaller

```sh
sudo apt remove <APP_ID>
systemctl --user restart APPLaunch
```

---

## Notes techniques

- **Écran** : `/dev/fb0` (= `/dev/fb_lcd`), 320×170, RGB565 (16 bits), stride 640. `cz.Screen` convertit l'image Pillow avec numpy.
- **Clavier** : `/dev/input/cardputer-zero-internal`, codes touches Linux standard (`input-event-codes.h`). `cz.Keyboard` prend l'exclusivité (`EVIOCGRAB`), donc le lanceur ne reçoit pas les touches pendant que l'appli tourne.
- **Utilisateur** : le lanceur est un service systemd utilisateur (`APPLaunch.service`). L'appli tourne avec ton utilisateur, qui doit être dans les groupes `video` et `input` (c'est le cas par défaut).
- **Dépendances** : `python3`, `python3-numpy`, `python3-pil`, déjà présents sur l'image CardputerZero. Pour en ajouter, complète la ligne `Depends:` dans `build_deb.sh`.

## Pièges courants

- **Scripts qui plantent avec `\r` ou `bad interpreter`** : fins de ligne Windows. Le `.gitattributes` fourni les corrige au commit. En cas de doute : `sed -i 's/\r$//' *.sh`.
- **Lancer les scripts avec `sh`** (`sh build_deb.sh`) : Git sous Windows ne conserve pas toujours le droit d'exécution.
- **`apt` dit que c'est déjà à jour** : tu as oublié d'incrémenter `VERSION`. `get.sh` force la réinstallation, mais le numéro de version reste la référence.
- **L'icône n'apparaît pas** : relance le lanceur (`systemctl --user restart APPLaunch`) et vérifie que `<APP_ID>.desktop` est bien dans `/usr/share/APPLaunch/applications/`.

## Licence

Voir [LICENSE](LICENSE).
