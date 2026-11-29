"""번역 결과 검사: python tools/check_out.py NN  (trans/batch_NN.json 과 trans/out_NN.json 비교)
검사: 누락 id, max 바이트 초과, 허용되지 않은 문자, 서식지정자(%s %d ...) 불일치, elf 의 \\n 개수 불일치(경고)."""
import json, re, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANGUL = set(bytes([a, b]).decode('cp949') for a in range(0xb0, 0xc9) for b in range(0xa1, 0xff))
SYM = set('　「」『』【】・…―○◇□△※→↓～①②③ⅡⅦ＜＞×')
def nbytes(s):
    return sum(1 if ord(c) < 0x80 else 2 for c in s)
def bad_chars(s):
    return sorted(set(c for c in s if not (ord(c) < 0x80 or c in HANGUL or c in SYM)))
FMT = re.compile(r'%[-0-9.]*[sdxXcf%]')
def check(nn):
    B = json.load(open(os.path.join(W, 'trans', f'batch_{nn}.json'), encoding='utf-8'))
    O = json.load(open(os.path.join(W, 'trans', f'out_{nn}.json'), encoding='utf-8'))
    errs = 0
    for e in B:
        k = str(e['id']); ja = e['ja']
        if k not in O: print('MISSING', k, ja[:30]); errs += 1; continue
        ko = O[k]
        if ko == ja: continue  # 원문 유지(깨진 문자열)
        if e.get('max') and nbytes(ko) > e['max']:
            print(f'TOO LONG id={k} {nbytes(ko)}>{e["max"]}: {ko}'); errs += 1
        bc = bad_chars(ko)
        if bc: print(f'BAD CHARS id={k} {bc}: {ko[:40]}'); errs += 1
        if FMT.findall(ja.replace('％', '%')) != FMT.findall(ko):
            print(f'FORMAT id={k}: {FMT.findall(ja)} vs {FMT.findall(ko)}'); errs += 1
        if e['kind'] == 'elf' and ja.count('\n') != ko.count('\n'):
            print(f'warn newline id={k}: {ja.count(chr(10))} vs {ko.count(chr(10))}')
        if e['kind'] == 'elf' and not e.get('max') and nbytes(ko) > len(ja.encode('cp932')) * 1.3 + 4 and len(ja) <= 12:
            print(f'warn long label id={k}: {ja} -> {ko}')
    print(f'batch {nn}: {len(B)} items, errors {errs}')
    return errs
if __name__ == '__main__':
    for a in sys.argv[1:]: check(a)
