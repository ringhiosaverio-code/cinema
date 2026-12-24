"""Subtitles that stay off until somebody asks for them: ffmpeg always lights the first subtitle track, some players then show it.  python spenti.py FILE.mp4"""
import sys, struct
def scatole(f, a, b):
    while a < b:
        f.seek(a); n, k = struct.unpack('>I4s', f.read(8)); h = 8
        if n == 1: n = struct.unpack('>Q', f.read(8))[0]; h = 16
        n = n or b - a; yield k, a + h, a + n; a += n
def spegni(p):
    with open(p, 'r+b') as f:
        f.seek(0, 2); fine = f.tell(); fatto = 0
        for k, a, b in scatole(f, 0, fine):
            if k != b'moov': continue
            for k, a, b in scatole(f, a, b):
                if k != b'trak': continue
                T = {k: a for k, a, b in scatole(f, a, b)}; tipo = None
                for k, a2, b2 in scatole(f, a, b):
                    if k == b'mdia':
                        for q, c, d in scatole(f, a2, b2):
                            if q == b'hdlr': f.seek(c + 8); tipo = f.read(4)
                if tipo in (b'sbtl', b'text', b'subt'): f.seek(T[b'tkhd'] + 3); v = f.read(1)[0]; f.seek(T[b'tkhd'] + 3); f.write(bytes([v & ~1])); fatto += 1; print(tipo.decode(), v, '->', v & ~1)
    return fatto
if __name__ == '__main__': spegni(sys.argv[1])
