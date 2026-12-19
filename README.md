# Xenosaga Episode I Reloaded — English Patch

English translation for *Xenosaga Episode I Reloaded: Chikara e no Ishi* (PS2, Japan only).

## What the patch does

It builds an English version of the Japanese *Reloaded* disc:

- **Story, menus, items, battles and U.M.N.:** the official English script from the US release,
  *Xenosaga Episode I: Der Wille zur Macht*.
- **Cutscenes:** the US release's English subtitles, timed to the English voice acting.
- **Text only *Reloaded* has:** translated by hand.

The patch contains no game data. It builds the English disc from your own copies of both games and leaves
your original files unchanged.

## You need

- Your own unmodified ISO dumps of both games:

  | Game | SHA-1 |
  |---|---|
  | Xenosaga Episode I Reloaded - Chikara e no Ishi (Japan) | `8d0b2a84f27f54247981877d130aa573bf558d09` |
  | Xenosaga Episode I - Der Wille zur Macht (USA) | `a332b6fc32be58a20751049a2d78ef8a6ef83b2a` |

- About 9 GB of free disk space

## How to patch (Windows)

1. Download `XenosagaReloaded_ENG_Patcher_v1.1.exe` from [Releases](../../releases).
2. Open it. If Windows warns about an unknown app, click **More info**, then **Run anyway**.
3. Click **Browse...** to choose your Japanese ISO, then your US ISO.
4. Click **Patch**. It checks both discs, builds `Xenosaga Episode I Reloaded ENG (v1.1).iso` and verifies
   it. This takes a few minutes.

**Mac / Linux:** download `XenosagaReloaded_ENG_v1.1_python.zip`, unzip it and run
`python3 xenosaga_reloaded_eng_patcher.py` (Python 3.8+ with Tkinter). The same window opens. Without a
window: `python3 xenosaga_reloaded_eng_patcher.py JAPAN.iso USA.iso [OUTPUT.iso]`

## How to play

Open the patched ISO in [PCSX2](https://pcsx2.net/). PCSX2 needs a BIOS dumped from your own PS2.

PCSX2 lists the game under its Japanese title, because it names games by disc serial. To show the English
title, turn on **Settings → Interface → Prefer English Game Titles**.

## Known issues

- The Event Replay scene thumbnails still show small Japanese subtitles.
- The BB Navigator hard-drive install screens are in Japanese.

Found a problem? Open an issue with a screenshot and where it happened in the game.
