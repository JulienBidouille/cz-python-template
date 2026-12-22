# CardputerZero native Python app template

🇬🇧 English · [🇫🇷 Français](README.fr.md)

**A template for building, packaging and deploying a Python app on a pocket-sized Linux computer.**

It covers the whole path from source code to an installed app: Python code, shell scripts, a Debian package (`.deb`) managed by `apt`, a restart of the systemd user service, and installation from GitHub.

![The example app "Mon App" in the CardputerZero launcher](docs/screenshot.jpg)

> Independent project, not affiliated with M5Stack.

A starter template for writing **native Python apps** on the **M5Stack CardputerZero** (Raspberry Pi CM0, Linux). Your app:

- ✅ draws directly on the LCD (framebuffer `/dev/fb0`, 320×170) with Pillow
- ✅ reads the built-in keyboard (raw evdev, no extra module needed)
- ✅ gets **its own icon in the APPLaunch launcher**, just like the official apps
- ✅ is packaged as a **`.deb`** that the OS recognizes (`apt install`, `apt remove`, version-based upgrades)
- ✅ installs **straight from GitHub with one command**, no file transfer needed

**Try it now** on your CardputerZero (installs the example app). Download the script, read it, then run it:
```sh
curl -fsSLO https://raw.githubusercontent.com/JulienBidouille/cz-python-template/main/get.sh
less get.sh
sh get.sh
```
The script uses `sudo` to install the package, so check what it does first. If you already trust this repository, the short version is `curl -fsSL https://raw.githubusercontent.com/JulienBidouille/cz-python-template/main/get.sh | sh`.

> ⚠️ **Known limitation:** the package is recognized by **the OS (dpkg/apt)** but **not by the M5Stack AppStore**.
> The AppStore only lists apps from its online registry, so an app installed with this template won't show up there. You remove it with `sudo apt remove <APP_ID>`, not from the Store.
> To appear in the Store, the app must be published to the official registry with M5Stack's `czdev` tool (*CardputerZero-AppBuilder* project). It then becomes public and goes through review.

---

## Layout

```
.
├── app.env          ← app identity (APP_ID, name, description, author): the ONLY file to edit to rename it
├── VERSION          ← version number (bump it for every update)
├── src/
│   ├── main.py      ← YOUR APP (entry point)
│   └── cz.py        ← mini-library: Screen, Keyboard, App, font(), key codes
├── assets/
│   └── icon.png     ← launcher icon (64×64 RGBA PNG)
├── docs/            ← README pictures
├── build_deb.sh     ← builds dist/<APP_ID>_<VERSION>_all.deb
├── get.sh           ← install/update from GitHub (curl | sh)
├── dev.sh           ← runs the app from source while developing
├── .gitattributes   ← forces Unix line endings (essential if you edit on Windows)
└── .gitignore
```

### Where the files end up on the device

| Path | Content |
|---|---|
| `/usr/share/APPLaunch/bin/<APP_ID>` | small launch script (the `Exec=` of the `.desktop`) |
| `/usr/share/APPLaunch/share/<APP_ID>/` | all of `src/` + `assets/` |
| `/usr/share/APPLaunch/applications/<APP_ID>.desktop` | launcher entry (generated from `app.env`) |
| `/usr/share/APPLaunch/share/images/<APP_ID>.png` | icon shown in the launcher |

---

## Quick start

1. Click **Use this template** to create your own repository.
2. **Edit `app.env`**:
   ```sh
   APP_ID=weather          # lowercase letters, digits, dashes
   APP_NAME="Weather"
   APP_DESC="Tiny weather station"
   MAINTAINER="You"
   ```
3. **Replace `assets/icon.png`** with your icon (64×64 PNG, transparent background recommended).
4. **Write your app** in `src/main.py`. You can add more `.py` files or resources in `src/` and `assets/`.
5. **Set your repository** in `get.sh`: `REPO="your-user/your-repo"`.

---

## Writing the app

`src/main.py` subclasses `cz.App` and overrides two methods:

```python
import cz
from PIL import Image, ImageDraw

class MyApp(cz.App):
    def draw(self):                  # returns a 320x170 image
        img = Image.new("RGB", (cz.W, cz.H), (0, 0, 0))
        ImageDraw.Draw(img).text((10, 10), "Hello!", font=cz.font(20), fill="white")
        return img

    def on_key(self, code):          # return False to quit (back to the launcher)
        return code not in cz.BACK_KEYS

MyApp().run()
```

- `draw()` is called after every key press, and at least every `fps_timeout` seconds (1 s by default) for screens that update on their own.
- Ready-made key sets: `cz.UP_KEYS`, `DOWN_KEYS`, `LEFT_KEYS`, `RIGHT_KEYS`, `OK_KEYS`, `BACK_KEYS`. Arrows also work through `;` `.` `,` `/`.
- On exit, `cz.App` releases the keyboard and clears the screen. The launcher takes over again thanks to `Sysplause=true` in the `.desktop`.
- **Preview without a CardputerZero** (on a PC with Pillow and numpy, Windows included):
  ```sh
  pip install pillow numpy
  python src/main.py --screenshot preview.png
  ```

### Live development on the device (SSH)

```sh
git clone https://github.com/your-user/your-repo && cd your-repo
sh dev.sh
```
`dev.sh` pauses the launcher, runs `src/main.py`, then restarts the launcher when you quit (Esc).

---

## Build and install the package

On the CardputerZero:
```sh
sh build_deb.sh
sudo apt install ./dist/<APP_ID>_<VERSION>_all.deb
systemctl --user restart APPLaunch        # makes the icon appear
```

## Install from GitHub (no file transfer)

The repository must be **public**. On the CardputerZero:
```sh
curl -fsSL https://raw.githubusercontent.com/your-user/your-repo/main/get.sh | sh
```
`get.sh` downloads the repository, builds the `.deb`, installs it with `apt` (dependencies included) and restarts the launcher.

**Updating:** bump `VERSION`, push to GitHub, then run the same command again.

## Uninstall

```sh
sudo apt remove <APP_ID>
systemctl --user restart APPLaunch
```

---

## Technical notes

- **Display:** `/dev/fb0` (= `/dev/fb_lcd`), 320×170, RGB565 (16-bit), stride 640. `cz.Screen` converts the Pillow image with numpy.
- **Keyboard:** `/dev/input/cardputer-zero-internal`, standard Linux key codes (`input-event-codes.h`). `cz.Keyboard` grabs the device (`EVIOCGRAB`), so the launcher doesn't receive keys while your app runs.
- **User:** the launcher is a systemd user service (`APPLaunch.service`). The app runs as your user, who must be in the `video` and `input` groups (the default).
- **Dependencies:** `python3`, `python3-numpy`, `python3-pil`, already on the CardputerZero image. To add more, extend the `Depends:` line in `build_deb.sh` (use `apt` packages, not `pip`).

## Common pitfalls

- **Scripts fail with `\r` or `bad interpreter`:** Windows line endings. The provided `.gitattributes` fixes them on commit. If in doubt: `sed -i 's/\r$//' *.sh`.
- **Run scripts with `sh`** (`sh build_deb.sh`): Git on Windows doesn't always keep the executable bit.
- **`apt` says it's already up to date:** you forgot to bump `VERSION`. `get.sh` forces a reinstall, but the version number is what counts.
- **The icon doesn't show up:** restart the launcher (`systemctl --user restart APPLaunch`) and check that `<APP_ID>.desktop` is in `/usr/share/APPLaunch/applications/`.

## License

See [LICENSE](LICENSE).
