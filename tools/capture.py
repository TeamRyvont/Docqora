"""Drive Docqora through its control port; capture only its own window: stills + a demo video."""
import json, os, pathlib, secrets, shutil, socket, subprocess, sys, threading, time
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
def still(n): time.sleep(.8); c('ui.screenshot', path=str(out / n))

stop, shots = threading.Event(), []
def rec():
    r = C()
    while not stop.is_set():
        p = fr / f'{len(shots):05}.png'; t = time.time()
        try: r('ui.screenshot', path=str(p)); shots.append((t, p))
        except RuntimeError as e: print('frame', e)
        time.sleep(max(0, .08 - (time.time() - t)))

def typ(s, d=.035):
    for i in range(0, len(s), 2): do('text.insert', text=s[i:i + 2]); time.sleep(d)
def para(style, s, d=.035):
    do('para.style', style=style); typ(s, d); do('text.newParagraph')

try:
    c('ui.resize', width=1360, height=850); time.sleep(2)
    do('ui.theme', value='light'); still('start.png')
    do('file.new'); do('ui.backstage', value=False); time.sleep(1)
    do('ui.tab', tab='Home'); do('view.zoom', value=100)
    t = threading.Thread(target=rec); t.start(); time.sleep(1)
    para('Title', 'Garden Club Yearbook')
    para('Heading1', 'A good year outdoors')
    para('Normal', 'Docqora keeps writing simple: open it, type, and the page looks right. This short document was typed live while the window was being recorded.', .02)
    para('Heading1', 'What we grew')
    for s in ('Tomatoes and peppers in the south beds', 'Herbs along the kitchen path', 'Sunflowers by the gate'):
        do('para.style', style='Normal'); typ(s, .02); do('text.newParagraph')
    do('ui.tab', tab='Insert'); time.sleep(1)
    do('insert.chart', type='column'); time.sleep(2)
    do('caret.docStart'); time.sleep(1.5); still('editor.png')
    for x in ('Design', 'Layout', 'References', 'Review', 'View', 'Home'): do('ui.tab', tab=x); time.sleep(.9)
    do('ui.theme', value='dark'); time.sleep(2); still('dark.png')
    do('ui.theme', value='light'); time.sleep(1.2)
    do('ui.backstage', value=True); time.sleep(1.5); still('file-page.png')
    do('ui.backstage', value=False); time.sleep(1.5)
    stop.set(); t.join()
    do('file.saveAs', path=str(work / 'demo.docx'))
    do('file.exportPdf', path=str(work / 'demo.pdf'))
    with open(work / 'list.txt', 'w') as f:
        for i, (a, p) in enumerate(shots):
            d = (shots[i + 1][0] if i + 1 < len(shots) else a + 1) - a
            f.write(f"file '{p.as_posix()}'\nduration {d:.3f}\n")
    print('frames', len(shots), 'seconds', round(shots[-1][0] - shots[0][0], 1))
finally:
    stop.set()
    try: C()('app.quit', force=True)
    except Exception: pass
    try: app.wait(20)
    except subprocess.TimeoutExpired: app.kill()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(work / 'list.txt'), '-vf', 'fps=20,scale=1360:-2:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '22', '-movflags', '+faststart', str(out / 'demo.mp4')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'demo.mp4'), '-vf', 'fps=8,scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none', str(out / 'demo.gif')], check=True)
for p in sorted(out.iterdir()): print(p.name, p.stat().st_size)
print('failures', bad)
