"""Pictures of single features for the readme, each from a fresh start of the app.

    python tools/feature_shots.py <docqora> <docqora-cli> <out folder> <work folder> [--dry]
--dry runs every command without taking the pictures (for a locked screen).
"""
import json, os, pathlib, random, secrets, shutil, socket, subprocess, sys, time
exe, cli = sys.argv[1:3]
out, work = (pathlib.Path(a).resolve() for a in sys.argv[3:5])
dry = '--dry' in sys.argv
shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True); out.mkdir(parents=True, exist_ok=True)
port = 7990

def doc(name, md):
    (work / f'{name}.md').write_text(md, encoding='utf-8')
    subprocess.run([cli, 'convert', str(work / f'{name}.md'), str(work / f'{name}.docx')], check=True, capture_output=True)
    return str(work / f'{name}.docx')

def scene(name, steps, file=None, lang='en', settle=1.5):
    global port; port += 1; tok = secrets.token_hex(32)
    env = dict(os.environ, DOCQORA_PROFILE_DIR=str(work / f'p-{name}'), DOCQORA_CONTROL_TOKEN=tok, DOCQORA_LANGUAGE=lang)
    log = open(work / f'{name}.log', 'w')
    app = subprocess.Popen([exe, '--control', str(port)] + ([file] if file else []), env=env, stderr=log)
    for _ in range(150):
        try: k = socket.create_connection(('127.0.0.1', port), 90); break
        except OSError: time.sleep(.2)
    f = k.makefile('rw', encoding='utf-8', newline='\n')
    def c(m, **p):
        f.write(json.dumps({'id': 1, 'method': m, 'params': p}) + '\n'); f.flush(); r = json.loads(f.readline())
        if not r.get('ok'): raise RuntimeError(f"{name}: {m}: {r.get('error')}")
        return r.get('result')
    try:
        c('auth', token=tok); c('ui.resize', width=1360, height=850); time.sleep(1.5); c('ui.theme', value='light')
        steps(c); time.sleep(settle)
        if file:
            # A file that names fonts this computer lacks brings up the font dialog.
            for d in reversed(c('ui.inspect').get('dialogs') or []): c('ui.dialog.cancel', dialog=d['id'])
            time.sleep(1)
        if not dry:
            for i in range(8):
                try: c('ui.screenshot', path=str(out / f'{name}.png')); break
                except RuntimeError as e:
                    if 'changed while' not in str(e) or i == 7: raise
                    time.sleep(.4)
        print(name, 'ok', flush=True)
    finally:
        try: c('app.quit', force=True); app.wait(20)
        except Exception: app.kill()

def math(c):
    c('para.style', style='Heading1'); c('text.insert', text='A few useful equations'); c('text.newParagraph')
    for label, eq in (('Roots of a quadratic', 'x=(-b±√(b^2-4ac))/2a'), ('Normal curve', 'f(x)=1/(σ√(2π)) e^(-(x-μ)^2/(2σ^2))'),
                      ('Sum of squares', '∑_(k=1)^n▒k^2=(n(n+1)(2n+1))/6'), ('Gaussian integral', '∫_(-∞)^∞▒e^(-x^2) dx=√π')):
        c('para.style', style='Normal'); c('text.insert', text=label); c('text.newParagraph')
        c('insert.equation', linear=eq); c('caret.docEnd'); c('text.newParagraph')
    c('ui.tab', tab='Insert'); c('caret.docStart')

TABLE = '''# Workshop plan

Three sessions, one room, and everything people need to bring.

| Session | Time | Places | Bring |
|---|---|---|---|
| Bread for beginners | 10:00 | 12 | Apron |
| Pasta by hand | 12:30 | 10 | Rolling pin |
| Jam and pickles | 15:00 | 14 | Two jars |

## Notes

- Doors open fifteen minutes early.
- Recipes are printed and free to take home.
'''
def table(c):
    c('ui.tab', tab='Design'); c('view.navigationPane', value=True)

def review(c):
    c('caret.docEnd'); c('review.trackChanges', value=True)
    c('text.newParagraph'); c('text.insert', text='New: parking is free behind the hall.')
    c('caret.set', pos={'block': 1, 'off': 0}); c('caret.wordRight', extend=True); c('text.insert', text='Four ')
    c('caret.docStart'); c('caret.end', extend=True); c('review.newComment', text='Should the title name the town as well?')
    c('ui.tab', tab='Review')

WORLD = '''# नमस्ते, दुनिया

हिन्दी में लिखना उतना ही आसान है जितना अंग्रेज़ी में।

日本語の文章も、同じページに書けます。

การเขียนภาษาไทยก็ทำได้เช่นกัน

הכתיבה בעברית זורמת מימין לשמאל.

English sits next to all of them.
'''
def long_doc():
    r = random.Random(7)
    w = 'garden river market window letter summer paper silver morning quiet bridge simple number winter people measure yellow answer travel story build choose gentle carry bright follow under between around often never always'.split()
    return '\n\n'.join(f'## Section {i // 20 + 1}' if i % 20 == 0 else ' '.join(r.choice(w) for _ in range(60)).capitalize() + '.' for i in range(8000))
def long_steps(c):
    c('view.navigationPane', value=True); c('view.multiplePages'); time.sleep(4)

scene('equations', math)
plan = doc('workshop', TABLE)
scene('outline', table, plan)
scene('review', review, plan)
scene('languages', lambda c: c('ui.tab', tab='Home'), doc('world', WORLD), lang='hi')
scene('long-document', long_steps, doc('long', long_doc()), settle=4)
