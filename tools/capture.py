"""Drive Docqora through its control port; capture only its own window: stills + a demo video."""
import json, os, pathlib, secrets, shutil, socket, subprocess, sys, time
exe, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(sys.argv[3]).resolve(); shutil.rmtree(work, ignore_errors=True)
fr = work / 'frames'; fr.mkdir(parents=True); out.mkdir(parents=True, exist_ok=True)
PORT, TOK = 7983, secrets.token_hex(32)
env = dict(os.environ, DOCQORA_PROFILE_DIR=str(work / 'profile'), DOCQORA_CONTROL_TOKEN=TOK, DOCQORA_LANGUAGE='en')
app = subprocess.Popen([exe, '--control', str(PORT)], env=env, stderr=open(work / 'app.log', 'w'))

class C:
    def __init__(s):
        s.k = socket.create_connection(('127.0.0.1', PORT), 60); s.f = s.k.makefile('rw', encoding='utf-8', newline='\n'); s.n = 0
        s('auth', token=TOK)
    def __call__(s, m, **p):
        s.n += 1; s.f.write(json.dumps({'id': s.n, 'method': m, 'params': p}) + '\n'); s.f.flush()
        r = json.loads(s.f.readline())
        if not r.get('ok'): raise RuntimeError(f"{m}: {r.get('error')}")
        return r.get('result')
for _ in range(120):
    try: c = C(); break
    except OSError:
        if app.poll() is not None: sys.exit(f'app exited {app.returncode}: ' + (work / 'app.log').read_text())
        time.sleep(.5)
bad = []
def do(m, **p):
    try: return c(m, **p)
    except RuntimeError as e: bad.append(str(e)); print('FAILED', e)
def shot(path):
    for k in range(6):
        try: return c('ui.screenshot', path=str(path))
        except RuntimeError as e:
            # The app refuses a picture of a document that changed meanwhile; ask again.
            if 'changed while' not in str(e) or k == 5: raise
            time.sleep(.2)
def still(n): time.sleep(.8); shot(out / n)

shots = []   # (frame, seconds it stays on screen)
def frame(sec=.07):
    q = fr / f'{len(shots):05}.png'; shot(q); shots.append((q, sec))
def hold(sec):
    time.sleep(.6); frame(sec)

def typ(s, k):
    for i in range(0, len(s), k): do('text.insert', text=s[i:i + k]); frame()
def para(style, s, k=3):
    do('para.style', style=style); typ(s, k); do('text.newParagraph')

try:
    c('ui.resize', width=1360, height=850); time.sleep(2)
    do('ui.theme', value='light'); still('start.png')
    # The app starts with an empty document; file.new would open a second window, which it can't capture.
    do('ui.tab', tab='Home'); do('view.zoom', value=100)
    hold(1)
    para('Title', 'Garden Club Yearbook', 1)
    para('Heading1', 'A good year outdoors', 2)
    para('Normal', 'Docqora keeps writing simple: open it, type, and the page looks right. This short document was typed by a script while the window was being captured.')
    para('Heading1', 'What we grew', 2)
    for s in ('Tomatoes and peppers in the south beds', 'Herbs along the kitchen path', 'Sunflowers by the gate'): para('Normal', s)
    do('ui.tab', tab='Insert'); hold(1)
    do('insert.chart', type='column'); hold(2.5)
    do('caret.docStart'); hold(1.2); still('editor.png')
    for x in ('Design', 'Layout', 'References', 'Review', 'View', 'Home'): do('ui.tab', tab=x); hold(.9)
    do('ui.theme', value='dark'); hold(2.2); still('dark.png')
    do('ui.theme', value='light'); hold(1)
    do('ui.backstage', value=True); hold(2); still('file-page.png')
    do('ui.backstage', value=False); hold(1.5)
    do('file.saveAs', path=str(work / 'demo.docx'))
    do('file.exportPdf', path=str(work / 'demo.pdf'))
    with open(work / 'list.txt', 'w') as f:
        for q, sec in shots: f.write(f"file '{q.as_posix()}'\nduration {sec:.3f}\n")
    print('frames', len(shots))
finally:
    try: C()('app.quit', force=True)
    except Exception: pass
    try: app.wait(20)
    except subprocess.TimeoutExpired: app.kill()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(work / 'list.txt'), '-vf', 'fps=20,scale=1360:-2:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '22', '-movflags', '+faststart', str(out / 'demo.mp4')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'demo.mp4'), '-vf', 'fps=8,scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none', str(out / 'demo.gif')], check=True)
for p in sorted(out.iterdir()): print(p.name, p.stat().st_size)
if bad: sys.exit('failed commands: ' + '; '.join(bad))
