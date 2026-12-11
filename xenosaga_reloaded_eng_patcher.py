#!/usr/bin/env python3
"""Xenosaga Episode I Reloaded - English patch (two-disc patcher).

Builds the English version of Xenosaga Episode I Reloaded from two discs you own:
  * Xenosaga Episode I Reloaded - Chikara e no Ishi (Japan)      (the game that gets translated)
  * Xenosaga Episode I - Der Wille zur Macht (USA)               (source of the English movies and text)
The patch file contains neither game: it says which bytes to copy from each of your discs and adds only
what the translation changed.

Usage:  python xenosaga_reloaded_eng_patcher.py [JAPAN.iso USA.iso [OUTPUT.iso]]
With no arguments it asks for the files (you can drag and drop them into the window).
Needs Python 3.8 or newer; nothing else to install.
"""
import hashlib, json, lzma, os, struct, sys, time

PATCH_NAME = 'xenosaga_reloaded_eng.patch'
MAGIC = b'XSRENG\x00\x01'
CHUNK = 8 << 20
COPY_JP, COPY_US, ZERO, LIT = 0, 1, 2, 3


def read_patch(path):
    with open(path, 'rb') as f:
        if f.read(8) != MAGIC:
            raise SystemExit('%s is not a patch file for this patcher.' % path)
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


def sha1_file(path, label):
    h = hashlib.sha1(); size = os.path.getsize(path); done = 0; t = time.time()
    with open(path, 'rb') as f:
        while True:
            b = f.read(CHUNK)
            if not b: break
            h.update(b); done += len(b)
            if time.time() - t > 0.5:
                t = time.time(); print('\r  checking %s: %3d%%' % (label, done * 100 // size), end='', flush=True)
    print('\r  checking %s: done   ' % label)
    return h.hexdigest()


def check_input(path, want, label):
    if not os.path.isfile(path):
        raise SystemExit('File not found: %s' % path)
    if os.path.getsize(path) != want['size']:
        raise SystemExit('%s has the wrong size (%d bytes; expected %d).\n'
                         'You need an unmodified 1:1 dump of: %s' % (path, os.path.getsize(path), want['size'], want['name']))
    if sha1_file(path, label) != want['sha1']:
        raise SystemExit('%s is not the expected dump (SHA-1 differs).\n'
                         'You need an unmodified 1:1 dump of: %s (SHA-1 %s)' % (path, want['name'], want['sha1']))


def apply(head, ops, lit, jp_path, us_path, out_path):
    """Write the output (out_path None: only compute it); returns its SHA-1."""
    h = hashlib.sha1(); total = head['output']['size']; done = 0; lp = 0; t = time.time()
    zero = bytes(CHUNK)
    with open(jp_path, 'rb') as jp, open(us_path, 'rb') as us:
        out = open(out_path, 'wb') if out_path else None
        try:
            for tag, length, off in ops_iter(ops):
                if tag == LIT:
                    b = lit[lp:lp + length]; lp += length
                    h.update(b); out and out.write(b)
                else:
                    src = jp if tag == COPY_JP else us
                    if tag != ZERO: src.seek(off)
                    left = length
                    while left:
                        m = min(left, CHUNK)
                        b = zero[:m] if tag == ZERO else src.read(m)
                        if len(b) != m: raise SystemExit('Unexpected end of an input file.')
                        h.update(b); out and out.write(b); left -= m
                done += length
                if time.time() - t > 0.5:
                    t = time.time(); print('\r  building: %3d%%' % (done * 100 // total), end='', flush=True)
        finally:
            if out: out.close()
    print('\r  building: done   ')
    if done != total or lp != len(lit):
        raise SystemExit('The patch file is damaged (sizes do not add up).')
    return h.hexdigest()


def ask(prompt):
    return input(prompt).strip().strip('"').strip("'").strip()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    patch = os.path.join(here, PATCH_NAME)
    if not os.path.isfile(patch):
        raise SystemExit('%s must be in the same folder as this script.' % PATCH_NAME)
    head, ops, lit = read_patch(patch)
    print(head['title'])
    print()
    args = sys.argv[1:]
    if len(args) >= 2:
        jp, us = args[0], args[1]
        out = args[2] if len(args) > 2 else None
    else:
        print('Drag each file into this window (or type its path), then press Enter.')
        jp = ask('Japanese disc  (%s):\n> ' % head['japan']['name'])
        us = ask('US disc        (%s):\n> ' % head['usa']['name'])
        out = None
    if not out:
        out = os.path.join(os.path.dirname(os.path.abspath(jp)), head['output']['name'])
    if os.path.abspath(out) in (os.path.abspath(jp), os.path.abspath(us)):
        raise SystemExit('The output file must not be one of the input discs.')
    print()
    print('1/2 Checking your discs (a few minutes)...')
    check_input(jp, head['japan'], 'Japanese disc')
    check_input(us, head['usa'], 'US disc')
    print('2/2 Building %s ...' % out)
    got = apply(head, ops, lit, jp, us, out)
    if got != head['output']['sha1']:
        raise SystemExit('The finished file did not verify (SHA-1 %s). Please report this.' % got)
    print()
    print('Done! Verified: %s' % out)
    print('Load it in PCSX2 like any other PS2 disc image.')


if __name__ == '__main__':
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0): print('\nERROR: %s' % e.code)
        code = 0 if e.code in (None, 0) else 1
    except KeyboardInterrupt:
        print('\nCancelled.'); code = 1
    else:
        code = 0
    if len(sys.argv) < 3:
        input('\nPress Enter to close.')
    sys.exit(code)
