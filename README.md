# Xenosaga Episode I Reloaded — English Patch

English translation for *Xenosaga Episode I Reloaded: Chikara e no Ishi* (PS2, Japan only).

## What the patch does

It turns your Japanese *Reloaded* disc image into an English one:

- **Story, menus, items, battles and U.M.N.:** the official English script from the US release,
  *Xenosaga Episode I: Der Wille zur Macht*.
- **Cutscenes:** the US release's English subtitles, timed to the English voice acting.
- **Text only *Reloaded* has:** translated by hand.

The patch contains no game data. It builds the English disc from your own copies of both games.

## You need

- Your own unmodified ISO dumps of both games:

  | Game | SHA-1 |
  |---|---|
  | Xenosaga Episode I Reloaded - Chikara e no Ishi (Japan) | `8d0b2a84f27f54247981877d130aa573bf558d09` |
  | Xenosaga Episode I - Der Wille zur Macht (USA) | `a332b6fc32be58a20751049a2d78ef8a6ef83b2a` |

- [Python 3.8 or newer](https://www.python.org/downloads/)
- About 9 GB of free disk space

## How to patch

1. Download the zip from [Releases](../../releases) and unzip it.
2. Double-click `xenosaga_reloaded_eng_patcher.py`.
3. Drag the Japanese ISO into the window and press Enter. Do the same with the US ISO.
4. The patcher checks both discs, writes `Xenosaga Episode I Reloaded ENG (v1.0).iso` next to the Japanese
   ISO and verifies it. This takes a few minutes.

From a terminal: `python xenosaga_reloaded_eng_patcher.py JAPAN.iso USA.iso [OUTPUT.iso]`

## How to play

Open the patched ISO in [PCSX2](https://pcsx2.net/). PCSX2 needs a BIOS dumped from your own PS2.

## Known issues

- The Event Replay scene thumbnails still show small Japanese subtitles.
- The BB Navigator hard-drive install screens are in Japanese.

Found a problem? Open an issue with a screenshot and where it happened in the game.
