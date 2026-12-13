<p align="center"><img src="docs/logo.png" width="120" alt="Adraxz logo"></p>

<h1 align="center">Adraxz</h1>

<p align="center">A small, glassy Spotify player for Windows. It plays music by itself, with no Spotify app needed.</p>

<p align="center"><a href="../../releases/latest"><b>Download the latest version</b></a></p>

![Adraxz](docs/main.png)

## Features

- **Plays music by itself.** Adraxz runs Spotify's official Web Playback SDK inside its own window. It shows up in Spotify as a device called "Adraxz", so you can also control it from your phone.
- **Glass look.** On Windows 11 the window is see-through, with your wallpaper blurred behind it.
- **Your library.** Playlists, saved albums, liked songs and search. The song that's playing is marked in every list.
- **Now Playing view with lyrics.** The cover on the left and the song's words on the right, lighting up line by line as they're sung. Click a line to jump there.
- **DJ.** A mix of your own music in short sets (on repeat lately, an artist spotlight, a year to go back to, songs you haven't played in a while, all-time favourites), with a voice that introduces each set while the music gets quieter. Click the DJ button to switch it up. The voice is Windows' own, so it works offline. This is Adraxz's own DJ: Spotify's DJ isn't available to other apps.
- **Mini player.** A small strip that stays on top of other windows and can be dragged anywhere.
- **Discord status.** Optionally shows "Listening to Adraxz" with the song and cover on your Discord profile.
- **Updates itself.** Settings → About → Update downloads only the files that changed, usually around 100 KB.
- **Light.** It uses Edge WebView2, which is already part of Windows, not a bundled browser, and is tuned to use as little memory as it can: about 270 MB while playing, less while minimized.

| Now Playing | Mini player |
| --- | --- |
| ![Now Playing](docs/now-playing.png) | ![Mini player](docs/mini-player.png) |

## Install

You need Windows 10 or 11 (64-bit) and **Spotify Premium**. Spotify only lets Premium accounts play music in other apps.

1. Download `Adraxz-<version>.zip` from [Releases](../../releases/latest) and unzip it somewhere you keep programs, for example Documents. Don't use Program Files, because Adraxz needs to write there to update itself.
2. Open `Adraxz.exe`. Adraxz isn't code-signed, so Windows may say "Windows protected your PC". Click **More info**, then **Run anyway**.
3. Click **Connect Spotify** and follow the steps. Adraxz walks you through making your own free Spotify developer app, which takes about two minutes, once.

![Connecting Spotify](docs/connect.png)

**Why your own developer app?** Spotify only lets a few people use each developer app, so everyone uses their own. The app is free and only takes a minute to make. Your Client ID stays on your PC.

## Privacy

Adraxz has no servers and collects nothing. It talks to:

- **Spotify**, for logging in, your library and playback. Your login is saved on your PC in `%LOCALAPPDATA%\MonoPlayer`, and the backup copy is encrypted for your Windows account.
- **GitHub**, to check for updates. It only downloads files from this project's update repository.
- **LRCLIB** (lrclib.net), a free, open lyrics library, for the lyrics in Now Playing. Only the song's title, artist, album and length are sent. You can turn lyrics off in Settings.
- **Discord**, only if you turn on Discord status. This goes through the Discord app on your own PC.

## Build it yourself

You need Python 3.12 on Windows.

```powershell
pip install pywebview pyinstaller
python app.py
```

`python app.py` opens Adraxz in demo mode with sample music. `python build.py "what changed"` builds `Adraxz.exe` with PyInstaller and prepares the update files and the zips.

- `app.py`: the window, the glass, the local login server, the mini player, Discord status and updates.
- `launcher.py`: what `Adraxz.exe` runs. It loads `app.py`, which ships next to it, so updates stay small.
- `ui/`: the interface (HTML, CSS and JavaScript), including the Spotify login (PKCE, no secret) and playback.

## Disclaimer

Adraxz is an independent hobby project. It isn't made by, endorsed by or connected to Spotify. Spotify is a trademark of Spotify AB. Adraxz is free, and you use it with your own Spotify account and developer app, under Spotify's terms.

## License

[MIT](LICENSE)
