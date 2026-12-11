#!/usr/bin/env python3
"""Xenosaga Episode I Reloaded - English Patch.

Builds the English version of Xenosaga Episode I Reloaded from two discs you own:
  * Xenosaga Episode I Reloaded - Chikara e no Ishi (Japan)   (the game that gets translated)
  * Xenosaga Episode I - Der Wille zur Macht (USA)            (source of the English movies and text)
The patch contains neither game: it copies what it needs from your two discs and adds the translation.

Open it to get a window: choose the two ISOs, press Patch.
Command line: xenosaga_reloaded_eng_patcher.py JAPAN.iso USA.iso [OUTPUT.iso]
"""
import hashlib, json, lzma, os, struct, sys, threading, time

VERSION = 'v1.0'
PATCH_NAME = 'xenosaga_reloaded_eng.patch'
MAGIC = b'XSRENG\x00\x01'
CHUNK = 8 << 20
COPY_JP, COPY_US, ZERO, LIT = 0, 1, 2, 3


class PatchError(Exception):
    pass


class Cancelled(Exception):
    pass


# ------------------------------------------------------------------------------------------ patch core
def patch_path():
    base = getattr(sys, '_MEIPASS', None) or os.path.dirname(os.path.abspath(__file__))   # inside the .exe
    return os.path.join(base, PATCH_NAME)


def read_patch(path):
    if not os.path.isfile(path):
        raise PatchError('%s is missing. Keep it next to the patcher.' % PATCH_NAME)
    with open(path, 'rb') as f:
        if f.read(8) != MAGIC:
            raise PatchError('%s is not a patch file for this patcher.' % path)
        n = struct.unpack('<I', f.read(4))[0]
        head = json.loads(f.read(n).decode('utf-8'))
        ops = lzma.decompress(f.read(head['ops_packed']))
        lit = lzma.decompress(f.read(head['lit_packed']))
    return head, ops, lit


def ops_iter(ops):
    p, n = 0, len(ops)
    def varint():
        nonlocal p
        v = s = 0
        while True:
            b = ops[p]; p += 1
            v |= (b & 0x7f) << s; s += 7
            if b < 0x80: return v
    while p < n:
        tag = ops[p]; p += 1
        length = varint()
        yield tag, length, (varint() if tag in (COPY_JP, COPY_US) else 0)


def _noop(*a): pass


def check_input(path, want, label, progress=_noop, cancel=None):
    """progress(text, fraction). Raises PatchError if the file is not the expected disc."""
    if not path or not os.path.isfile(path):
        raise PatchError('The %s was not found:\n%s' % (label, path))
    if os.path.getsize(path) != want['size']:
        raise PatchError('The %s is not the right disc image (wrong size).\n\n'
                         'Choose an unmodified 1:1 ISO of:\n%s' % (label, want['name']))
    h = hashlib.sha1(); size = want['size']; done = 0
    with open(path, 'rb') as f:
        while True:
            if cancel and cancel.is_set(): raise Cancelled()
            b = f.read(CHUNK)
            if not b: break
            h.update(b); done += len(b)
            progress('Checking the %s...' % label, done / size)
    if h.hexdigest() != want['sha1']:
        raise PatchError('The %s is not the expected dump (its checksum differs).\n\n'
                         'Choose an unmodified 1:1 ISO of:\n%s\nSHA-1 %s' % (label, want['name'], want['sha1']))


def apply(head, ops, lit, jp_path, us_path, out_path, progress=_noop, cancel=None):
    """Build the output (out_path None: only compute it). Returns its SHA-1."""
    h = hashlib.sha1(); total = head['output']['size']; done = 0; lp = 0
    zero = bytes(CHUNK)
    ok = False
    out = open(out_path, 'wb') if out_path else None
    try:
        with open(jp_path, 'rb') as jp, open(us_path, 'rb') as us:
            for tag, length, off in ops_iter(ops):
                if cancel and cancel.is_set(): raise Cancelled()
                if tag == LIT:
                    b = lit[lp:lp + length]; lp += length
                    h.update(b)
                    if out: out.write(b)
                else:
                    src = jp if tag == COPY_JP else us
                    if tag != ZERO: src.seek(off)
                    left = length
                    while left:
                        m = min(left, CHUNK)
                        b = zero[:m] if tag == ZERO else src.read(m)
                        if len(b) != m: raise PatchError('Unexpected end of an input disc image.')
                        h.update(b)
                        if out: out.write(b)
                        left -= m; done += m
                        progress('Building the English disc...', done / total)
                    continue
                done += length
                progress('Building the English disc...', done / total)
        if done != total or lp != len(lit):
            raise PatchError('The patch data is damaged (sizes do not add up).')
        ok = True
    finally:
        if out:
            out.close()
            if not ok:
                try: os.remove(out_path)
                except OSError: pass
    return h.hexdigest()


def run(jp, us, out, progress=_noop, cancel=None):
    """Check both discs, build out, verify it. Returns the output path."""
    head, ops, lit = read_patch(patch_path())
    if not out:
        out = os.path.join(os.path.dirname(os.path.abspath(jp)), head['output']['name'])
    if os.path.abspath(out) in (os.path.abspath(jp), os.path.abspath(us)):
        raise PatchError('The English ISO must be saved as a new file, not over one of your discs.')
    check_input(jp, head['japan'], 'Japanese disc', progress, cancel)
    check_input(us, head['usa'], 'US disc', progress, cancel)
    got = apply(head, ops, lit, jp, us, out, progress, cancel)
    if got != head['output']['sha1']:
        try: os.remove(out)
        except OSError: pass
        raise PatchError('The finished disc did not verify. Please report this.')
    return out


# ------------------------------------------------------------------------------------------ window
def gui():
    import queue
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    if sys.platform == 'win32':
        try:                                                     # sharp text on high-DPI screens
            import ctypes; ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    try:
        head = read_patch(patch_path())[0]
    except PatchError as e:
        root = tk.Tk(); root.withdraw(); messagebox.showerror('English Patch', str(e)); return

    root = tk.Tk()
    root.title('Xenosaga Episode I Reloaded - English Patch %s' % VERSION)
    root.resizable(False, False)
    frm = ttk.Frame(root, padding=16); frm.grid()
    ttk.Label(frm, text='Xenosaga Episode I Reloaded - English Patch %s' % VERSION,
              font=('Segoe UI', 12, 'bold')).grid(row=0, column=0, columnspan=3, sticky='w')
    ttk.Label(frm, wraplength=560, justify='left',
              text='Choose your Japanese Reloaded ISO and your US Der Wille zur Macht ISO, then press Patch. '
                   'The patcher checks both discs and builds a new, playable English ISO. '
                   'Your original files are not changed.').grid(row=1, column=0, columnspan=3, sticky='w', pady=(4, 12))

    jp_var, us_var, out_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    iso_types = [('PS2 disc image', '*.iso'), ('All files', '*.*')]

    def pick_jp():
        p = filedialog.askopenfilename(title='Japanese disc: ' + head['japan']['name'], filetypes=iso_types)
        if p:
            jp_var.set(os.path.normpath(p))
            if not out_var.get():
                out_var.set(os.path.join(os.path.dirname(os.path.normpath(p)), head['output']['name']))

    def pick_us():
        p = filedialog.askopenfilename(title='US disc: ' + head['usa']['name'], filetypes=iso_types)
        if p: us_var.set(os.path.normpath(p))

    def pick_out():
        p = filedialog.asksaveasfilename(title='Save the English ISO as', defaultextension='.iso',
                                         initialfile=head['output']['name'], filetypes=iso_types)
        if p: out_var.set(os.path.normpath(p))

    rows = (('Japanese disc (Reloaded):', jp_var, pick_jp),
            ('US disc (Der Wille zur Macht):', us_var, pick_us),
            ('Save English ISO as:', out_var, pick_out))
    buttons = []
    for i, (label, var, cmd) in enumerate(rows):
        ttk.Label(frm, text=label).grid(row=2 + i, column=0, sticky='w', pady=3)
        ttk.Entry(frm, textvariable=var, width=60).grid(row=2 + i, column=1, padx=6, pady=3)
        b = ttk.Button(frm, text='Browse...', command=cmd); b.grid(row=2 + i, column=2, pady=3); buttons.append(b)

    bar = ttk.Progressbar(frm, length=560, maximum=1000)
    bar.grid(row=5, column=0, columnspan=3, pady=(14, 4), sticky='we')
    status = tk.StringVar(value='Ready.')
    ttk.Label(frm, textvariable=status).grid(row=6, column=0, columnspan=2, sticky='w')
    patch_btn = ttk.Button(frm, text='Patch')
    patch_btn.grid(row=6, column=2, sticky='e')

    events = queue.Queue(); cancel = threading.Event(); state = {'busy': False, 'last': 0.0}

    def progress(text, frac):
        now = time.time()
        if now - state['last'] > 0.1 or frac >= 1:
            state['last'] = now; events.put(('progress', text, frac))

    def worker(jp, us, out):
        try:
            events.put(('done', run(jp, us, out, progress, cancel)))
        except Cancelled:
            events.put(('cancelled',))
        except PatchError as e:
            events.put(('error', str(e)))
        except OSError as e:
            events.put(('error', 'Could not read or write a file:\n%s' % e))
        except Exception as e:                                   # keep the window usable
            events.put(('error', 'Unexpected error: %r' % e))

    def set_busy(b):
        state['busy'] = b
        for w in buttons + [patch_btn]: w.state(['disabled'] if b else ['!disabled'])

    def poll():
        try:
            while True:
                ev = events.get_nowait()
                if ev[0] == 'progress':
                    status.set('%s %d%%' % (ev[1], int(ev[2] * 100))); bar['value'] = ev[2] * 1000
                    continue
                set_busy(False)
                if ev[0] == 'done':
                    bar['value'] = 1000; status.set('Done. Verified.')
                    messagebox.showinfo('English Patch', 'Done! The English ISO is ready and verified:\n\n%s\n\n'
                                        'Open it in PCSX2 to play.' % ev[1])
                elif ev[0] == 'cancelled':
                    bar['value'] = 0; status.set('Cancelled.')
                    if state.get('closing'): root.destroy(); return
                else:
                    bar['value'] = 0; status.set('Stopped.')
                    messagebox.showerror('English Patch', ev[1])
        except queue.Empty:
            pass
        root.after(100, poll)

    def start():
        jp, us, out = jp_var.get().strip().strip('"'), us_var.get().strip().strip('"'), out_var.get().strip().strip('"')
        if not jp or not us:
            messagebox.showwarning('English Patch', 'Choose both disc images first.'); return
        if out and os.path.exists(out) and not messagebox.askyesno('English Patch', '%s already exists. Replace it?' % out):
            return
        cancel.clear(); set_busy(True); status.set('Starting...'); bar['value'] = 0
        threading.Thread(target=worker, args=(jp, us, out or None), daemon=True).start()

    def on_close():
        if state['busy']:
            if messagebox.askyesno('English Patch', 'Patching is still running. Stop and close?'):
                state['closing'] = True; cancel.set()
            return
        root.destroy()

    patch_btn.configure(command=start)
    root.protocol('WM_DELETE_WINDOW', on_close)
    root.after(100, poll)
    root.mainloop()


# ------------------------------------------------------------------------------------------ command line
def cli(args):
    out_stream = sys.stdout or open(os.devnull, 'w')
    def say(*a): print(*a, file=out_stream, flush=True)
    last = {'t': 0.0, 'text': ''}
    def progress(text, frac):
        if time.time() - last['t'] > 1 or frac >= 1 or text != last['text']:
            last['t'] = time.time(); last['text'] = text
            say('  %s %d%%' % (text, int(frac * 100)))
    try:
        out = run(args[0], args[1], args[2] if len(args) > 2 else None, progress)
    except PatchError as e:
        say('ERROR: %s' % e); return 1
    say('Done! Verified: %s' % out)
    return 0


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        sys.exit(cli(sys.argv[1:]))
    try:
        gui()
    except ImportError:                                          # Python without tkinter
        print(__doc__); print('Usage: %s JAPAN.iso USA.iso [OUTPUT.iso]' % os.path.basename(sys.argv[0]))
