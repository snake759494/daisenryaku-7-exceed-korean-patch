"""번역 결과(work/trans)와 이미지 사양을 사람이 읽는 TSV 로 내보낸다: python work/tools/export_tsv.py"""
import json, glob, collections, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, 'work', 'tools'))
os.chdir(R)
U = json.load(open('work/trans/units.json', encoding='utf-8'))
S = json.load(open('work/trans/sites.json', encoding='utf-8'))
KO = {}
for f in sorted(glob.glob('work/trans/out_*.json')):
    KO.update({int(k): v for k, v in json.load(open(f, encoding='utf-8')).items()})
files = collections.defaultdict(set)
for s in S: files[s['unit']].add(s['file'])
def esc(t):
    return t.replace('\\', '\\\\').replace('\t', '\\t').replace('\r', '').replace('\n', '\\n')
cnt = {}
for kind, fn in (('elf', 'elf_strings_ko.tsv'), ('name', 'names_ko.tsv'), ('para', 'paragraphs_ko.tsv')):
    with open('translation/' + fn, 'w', encoding='utf-8', newline='') as o:
        o.write('id\tfiles\tja\tko\n'); n = 0
        for u in U:
            if u['kind'] != kind: continue
            o.write('%d\t%s\t%s\t%s\n' % (u['id'], ';'.join(sorted(files[u['id']])), esc(u['ja']), esc(KO.get(u['id'], u['ja'])))); n += 1
    cnt[kind] = n
import imgspecs
with open('translation/images_ko.tsv', 'w', encoding='utf-8', newline='') as o:
    o.write('archive\tentry\timage\tbox\tko\n'); n = 0
    for (a, e), sps in sorted(imgspecs.SPECS.items()):
        for sp in sps:
            for op in sp['ops']:
                if op.get('text', '').strip():
                    o.write('%s\t%d\t%d\t%s\t%s\n' % (a, e, sp['img'], op['box'], esc(op['text']))); n += 1
    cnt['image_labels'] = n
cnt['images'] = sum(len(v) for v in imgspecs.SPECS.values())
print(cnt, 'ja chars', sum(len(u['ja']) for u in U))
