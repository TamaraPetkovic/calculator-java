"""Black-box harness: sends lines through the real Start console process."""
from pathlib import Path
import json
import queue
import subprocess
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'target' / 'classes'
if not (BUILD / 'Start.class').is_file():
    raise SystemExit('Prvo pokrenite Maven: mvnw.cmd test (Windows) ili ./mvnw test (Linux/macOS).')
PROMPT = "Enter expression here (type 'exit' to quit):"


def read_line(stream, seconds=8):
    result = queue.Queue()
    threading.Thread(target=lambda: result.put(stream.readline()), daemon=True).start()
    try:
        return result.get(timeout=seconds).rstrip('\r\n')
    except queue.Empty:
        raise TimeoutError('Nema odgovora u zadatom roku')


def session(inputs):
    with tempfile.TemporaryFile(mode='w+', encoding='utf-8') as errors:
        process = subprocess.Popen(
            ['java', '-Dfile.encoding=UTF-8', '-cp', str(BUILD), 'Start'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors,
            text=True, encoding='utf-8', bufsize=1,
        )
        outputs = []
        timed_out = False
        try:
            prompt = read_line(process.stdout)
            assert prompt == PROMPT, prompt
            for expression in inputs:
                if process.poll() is not None:
                    break
                process.stdin.write(expression + '\n')
                process.stdin.flush()
                value = read_line(process.stdout)
                outputs.append(value)
                if not value:
                    process.wait(timeout=3)
                    break
            if process.poll() is None:
                process.stdin.write('exit\n')
                process.stdin.flush()
            process.wait(timeout=3)
        except (TimeoutError, subprocess.TimeoutExpired):
            timed_out = True
            process.kill()
            process.wait()
        except BrokenPipeError:
            process.wait(timeout=3)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            process.stdin.close()
            process.stdout.close()
        errors.seek(0)
        stderr = errors.read()
        return {'outputs': outputs, 'exit_code': process.returncode,
                'stderr': stderr, 'timeout': timed_out}


cases = [
    ('BB01','Sabiranje','4+5','9.0','osnovno'),
    ('BB02','Izraz iz zadatka','10+5*4+3','33.0','osnovno'),
    ('BB03','Prioritet množenja','2+3*4','14.0','osnovno'),
    ('BB04','Oduzimanje','10-3','7.0','osnovno'),
    ('BB05','Množenje','6*7','42.0','osnovno'),
    ('BB06','Deljenje','10/4','2.5','osnovno'),
    ('BB07','Jednak prioritet / pa *','8/4*2','4.0','osnovno'),
    ('BB08','Jednak prioritet * pa /','8*4/2','16.0','osnovno'),
    ('BB09','Jednak prioritet - pa +','10-3+2','9.0','osnovno'),
    ('BB10','Jednak prioritet + pa -','10+3-2','11.0','osnovno'),
    ('BB11','Oduzimanje sleva nadesno','10-3-2','5.0','osnovno'),
    ('BB12','Deljenje sleva nadesno','8/4/2','1.0','osnovno'),
    ('BB13','Početni minus','-5+2','-3.0','osnovno'),
    ('BB14','Početni plus','+5+2','7.0','osnovno'),
    ('BB15','Jedan broj','42','42.0','osnovno'),
    ('BB16','Nula','0','0.0','osnovno'),
    ('BB17','Decimalni operandi','0.5+0.25','0.75','osnovno'),
    ('BB18','Razmaci oko operanada',' 4 + 5 ','9.0','osnovno'),
    ('BB19','Neispravna slova','abc','ERROR','validacija'),
    ('BB20','Slovo uz broj','2a+3','ERROR','validacija'),
    ('BB21','Pogrešan početni operator','*5','ERROR','validacija'),
    ('BB22','Dva uzastopna plusa','5++2','ERROR','validacija'),
    ('BB23','Dve uzastopne kose crte','5//2','ERROR','validacija'),
    ('BB24','Samo razmaci','   ','ERROR','validacija'),
    ('BB25','Prazan unos','','ERROR','validacija'),
    ('BB26','Završni plus','1+','ERROR','validacija'),
    ('BB27','Završni minus','2-','ERROR','validacija'),
    ('BB28','Završno množenje','3*','ERROR','validacija'),
    ('BB29','Završno deljenje','4/','ERROR','validacija'),
    ('BB30','Završni operator u dužem izrazu','1+2+','ERROR','validacija'),
    ('BB31','Samo plus','+','ERROR','validacija'),
    ('BB32','Samo minus','-','ERROR','validacija'),
    ('BB33','Samo množenje','*','ERROR','validacija'),
    ('BB34','Samo deljenje','/','ERROR','validacija'),
    ('BB35','Više završnih operatora','1++','ERROR','validacija'),
    ('BB36','Deljenje nulom','5/0','ERROR','granice'),
    ('BB37','Nula kroz nulu','0/0','ERROR','granice'),
    ('BB38','Preciznost celog broja','16777216+1','16777217.0','granice'),
    ('BB39','Prekoračenje numeričkog opsega','3.4e38*2','ERROR','granice'),
    ('BB40','Specijalni NaN kao unos','NaN','ERROR','granice'),
    ('BB41','Specijalna beskonačnost kao unos','Infinity','ERROR','granice'),
    ('BB42','Negativan drugi operand uz množenje','2*-3','-6.0','prosireno'),
    ('BB43','Negativan drugi operand uz deljenje','6/-2','-3.0','prosireno'),
    ('BB44','Oduzimanje negativnog broja','5--2','7.0','prosireno'),
    ('BB45','Pozitivan eksponent','1e3+2','1002.0','prosireno'),
    ('BB46','Negativan eksponent','1e-3+2','2.001','prosireno'),
    ('BB47','Zagrade','2*(3+4)','14.0','van_obaveznog_opsega'),
    ('BB48','Decimalni zarez','1,5+2','3.5','van_obaveznog_opsega'),
    ('BB49','Dugačak izraz','+'.join(['1']*5000),'5000.0','robustnost'),
]
results = []
for case_id, title, expression, expected, category in cases:
    actual = session([expression])
    value = actual['outputs'][0] if actual['outputs'] else ''
    row = {'id': case_id, 'title': title, 'input': expression, 'expected': expected,
           'category': category, **actual,
           'matches_criterion': value == expected and actual['exit_code'] == 0 and not actual['timeout']}
    results.append(row)
    summary = actual['stderr'].splitlines()[0] if actual['stderr'] else value
    print(case_id, 'OK' if row['matches_criterion'] else 'ODSTUPANJE', summary[:140])

for case_id, title, expressions, expected in [
    ('BB50','Uzastopni ispravni izrazi',['4+5','7-2'],['9.0','5.0']),
    ('BB51','Prethodni rezultat nakon samog operatora',['4+5','*'],['9.0','ERROR']),
    ('BB52','Prethodni rezultat nakon kose crte',['7-2','/'],['5.0','ERROR']),
]:
    actual=session(expressions)
    row={'id':case_id,'title':title,'input':expressions,'expected':expected,'category':'sesija',**actual,
         'matches_criterion':actual['outputs']==expected and actual['exit_code']==0}
    results.append(row)
    print(case_id,'OK' if row['matches_criterion'] else 'ODSTUPANJE',actual['outputs'])

for case_id, data, expected, title in [
    ('BB53','exit\n',0,'Komanda za završetak'),
    ('BB54','',0,'Kraj ulaza bez izraza'),
    ('BB55','4+5\nexit\n',0,'Više redova u preusmerenom ulazu'),
]:
    process=subprocess.run(['java','-Dfile.encoding=UTF-8','-cp',str(BUILD),'Start'],input=data,text=True,encoding='utf-8',capture_output=True,timeout=10)
    row={'id':case_id,'title':title,'input':data,'expected_exit_code':expected,'category':'ulaz_izlaz',
         'stdout':process.stdout,'stderr':process.stderr,'exit_code':process.returncode,'matches_criterion':process.returncode==expected}
    results.append(row)
    print(case_id,'OK' if row['matches_criterion'] else 'ODSTUPANJE',process.stderr.splitlines()[:1])

output=ROOT/'test-evidence'/'black-box-results.json'
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print('TOTAL',len(results),'MATCHED',sum(x['matches_criterion'] for x in results),'OUTPUT',output)
