# lumen
Flip through a folder of PNG, GIF, PPM and PGM pictures with lumen, a plain Python and tkinter viewer with zoom and fit-to-window.

## Quick start

```
python3 app.py
```

Press `O`, choose a folder, and the first picture appears. Arrow keys move through the folder. That is the whole workflow.

Prefer a single file? Download `lumen.pyz` from the Releases page and run:

```
python3 lumen.pyz
```

## Requirements

- Python 3.8 or newer
- Tk 8.6 for PNG support (Tk 8.5 still opens GIF, PPM and PGM)
- On Debian or Ubuntu the Tk bindings are a separate package: `sudo apt install python3-tk`
- No third-party packages, no pip, no virtual environment

## What it does

- Lists every supported image in the chosen folder, sorted by name without regard to case
- Shows one picture at a time, centred on a dark canvas
- Steps forward and back, wrapping around at either end
- Zooms in whole-number steps up to 8x and shrinks down to one eighth
- Fits the picture to the window automatically, and refits when you resize
- Prints a status line under the canvas: file name, pixel size, file size on disk, zoom percentage, and position in the folder
- Reopens the folder you used last time

## Keys

| Key | Action |
| --- | --- |
| Right, Space | Next picture |
| Left, Backspace | Previous picture |
| Home | First picture |
| End | Last picture |
| `+` or `=` | Zoom in one step |
| `-` | Zoom out one step |
| `0` | Actual size, 100% |
| `F` | Fit to window |
| `O` | Choose a folder |

Every action also has a toolbar button along the top, so the mouse works just as well.

## How zoom works

tkinter's `PhotoImage` can only scale by integers. Enlarging calls `zoom(n)`, which repeats each pixel n times, and shrinking calls `subsample(n)`, which keeps every nth pixel. There is no smoothing in either direction.

lumen offers these steps: 1/8, 1/4, 1/3, 1/2, 1x, 2x, 3x, 4x, 6x and 8x. "Fit" walks that list and picks the largest step whose result still fits inside the canvas. A photo that is 1000 pixels wide in a 400 pixel window therefore lands on 1/3, not on a perfect 40%.

Small pixel-art sprites look good this way, since the blocks stay crisp. Large photographs look a bit rough when shrunk, because dropped pixels are not averaged. That is a trade-off of the toolkit, not a bug that more code here could fix.

## Where settings live

One small JSON file holds the last folder you opened:

- Linux and macOS: `~/.config/lumen/settings.json`
- Windows: `%APPDATA%\lumen\settings.json`

It is written when you close the window. Delete it and lumen starts empty. If the remembered folder has been removed or renamed, lumen quietly starts empty instead.

## Limitations

Being honest about what a tkinter-only viewer cannot do:

- **No JPEG, BMP, WebP, TIFF or SVG.** `PhotoImage` does not read them. Adding Pillow would fix that, but this project avoids dependencies on purpose.
- **PNG needs Tk 8.6.** The Tk 8.5 that ships with some older macOS Python builds will show a "cannot load" message in the status bar for PNGs.
- **Animated GIFs show their first frame.** There is no playback.
- **PPM and PGM must be binary.** Tk reads the P5 and P6 variants. Plain-text P2 and P3 files are refused.
- **No rotation, flipping, cropping or editing.** It is a viewer.
- **Huge images are slow.** Tk decodes the whole file into memory, and the zoom operation copies it again.
- **Subfolders are ignored.** Only files directly inside the chosen folder are listed.
- **The folder is read once.** New files added while lumen is open will not appear until you reopen the folder with `O`.

When a file cannot be decoded, lumen says so in the status bar and leaves the canvas blank. You can still press Next to move on.

## FAQ

**Why does a PNG show an error on my machine?**
Check `python3 -c "import tkinter; print(tkinter.TkVersion)"`. A result below 8.6 means no PNG decoder. Install a newer Python from python.org or your package manager.

**Can I open a single file instead of a folder?**
Not directly. Pick the folder that contains it, then step to the file by name order.

**Does lumen change or delete my pictures?**
No. It opens files read-only and has no delete or save feature.

**Why do some pictures look blocky when I zoom in?**
Zoom repeats pixels rather than interpolating them. See the zoom section above.

**Does it work on Windows?**
Yes, as long as your Python install included Tk, which the standard installer does by default.

## Tips

- Keep related pictures in one folder and name them with numeric prefixes such as `01-front.png`, since the order on screen is purely alphabetical.
- If a picture looks too small after Fit, press `+` once. Manual zoom stays in place while you step through the folder, whereas Fit recalculates for each file.
- Resize the window to make Fit choose a different step, which is handy for checking how an icon looks at several sizes.
- The status bar shows the zoom as a percentage, so you can read off exactly what scale you are looking at.

## Roadmap

- Optional slideshow timer
- Remember the window size between runs
- A thumbnail strip along the bottom
- Reload on file-system change

## Development notes

All the code lives in `app.py`. Folder listing, step selection and size formatting are small top-level functions (`list_images`, `fit_step`, `human_size`) that need no window, so you can import and call them from a script. Patches that keep the project dependency-free are welcome.

## License

MIT. See the LICENSE file in the release.
