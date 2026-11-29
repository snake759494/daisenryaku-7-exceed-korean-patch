"""이미지 한글화 사양. SPECS[(afs경로, 엔트리번호)] = [ {img, ops}, ... ]
afs 경로는 VFS 내부 경로, 엔트리는 AFS 안의 파일 번호."""
SPECS = {}
def add(afs, ent, img, ops):
    SPECS.setdefault((afs, ent), []).append(dict(img=img, ops=ops))
def _rowspan(afsp, ent, img, y0, y1, thr=560, dark=False, xr=None):
    import os, imgpatch, afs as _a, numpy as np
    raw = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vfs' + afsp), 'rb').read()
    o, s_ = _a.parse(raw)[ent]; im = np.array(imgpatch.to_image(imgpatch.load(raw[o:o + s_], img)))
    sub = im[y0:y1, :, :3].astype(int)
    m = (sub.sum(2) < thr) if dark else ((sub.sum(2) > thr) & (np.abs(sub[:, :, 0] - sub[:, :, 2]) < 40))
    m &= im[y0:y1, :, 3] > 200
    if xr: m[:, :xr[0]] = False; m[:, xr[1]:] = False
    xs = np.where(m.any(0))[0]; ys = np.where(m.any(1))[0]
    return int(xs.min()), int(y0 + ys.min()), int(xs.max() + 1), int(y0 + ys.max() + 1)
def mbtn_auto(afsp, ent, img, ys, texts, rh):
    out = []
    for y, t in zip(ys, texts):
        x0, ty0, x1, ty1 = _rowspan(afsp, ent, img, y, y + rh)
        out.append(dict(box=[x0 - 2, ty0 - 2, x1 - x0 + 4, ty1 - ty0 + 4], text=t, bold=1, fg=[232, 232, 232], thr=14, dil=1, fitgap=12, smart=True))
    return out


# ---- 커맨드 버튼 (system.afs#18)
CMD = ['이동', '점령', '공격', '변형', '착륙', '착함', '탑승', '행군', '방해', '교체', '발진', '강하', '보급', '정보', '색적', '합류', '해산']
for k in (0, 1, 2):
    add('/system/system.afs', 18, k, [dict(box=[40, i * 30 + 5, 48, 19], text=t, size=16, bold=1, thr=12 if k == 0 else 28) for i, t in enumerate(CMD)])
ALT = ['전체', '고공', '중공', '저공', '지상', '해상', '해중'] * 2
add('/system/system.afs', 18, 3, [dict(box=[12, i * 30 + 5, 48, 19], text=t, size=16, bold=1) for i, t in enumerate(ALT)])
B4 = [(8, '행군 실행'), (8, '목적지 변경'), (8, '설정 해제'), (8, '행군 실행'), (8, '목적지 변경'), (8, '설정 해제'),
      (36, '계층'), (8, '목적지 설정'), (36, '생산'), (36, '배치'), (36, '생산'), (36, '배치'), (36, '폭격'), (36, '수리')]
add('/system/system.afs', 18, 4, [dict(box=[x + 2 if x == 8 else x + 4, i * 30 + 5, 80 if x == 8 else 78 - x, 19], text=t, size=15 if x == 8 else 16, bold=1) for i, (x, t) in enumerate(B4)])

# ---- 맵 화면 우측 메뉴 (system.afs#13 img0) 11행 x 2열
M13 = ['부대 일람표', '지형 효과 일람표', '이동 타입 일람표', '병기 일람표', '진영 상황 일람표', '아군 시설 일람표',
       '색적 범위 변경', '시점 리셋', '수도로 이동', '전체 보급', '전체 행군']
add('/system/system.afs', 13, 0, [dict(box=[c * 256 + 54, i * 33 + 5, 150, 22], text=t, size=16, bold=1, italic=0.2, align='l',
                                        fg=[248, 248, 248], ol=[20, 30, 40], extend=2) for c in (0, 1) for i, t in enumerate(M13)])

# ---- 일람표 헤더 (system.afs#14 img0, img21)
TABS = [(32, '항'), (58, '헬'), (87, '차'), (115, '보'), (142, '함'), (169, '잠')]
def tabs(y): return [dict(box=[x, y, 21, 16], text=t, size=13, bold=1, fg=[230, 230, 235]) for x, t in TABS]
add('/system/system.afs', 14, 0, [
    dict(box=[292, 14, 205, 34], text='지형 효과 일람표', size=24, bold=1, extend=10, thr=16, dil=2),
    dict(box=[292, 84, 205, 32], text='진영 상황 일람표', size=24, bold=1, extend=10, thr=16, dil=2),
    dict(box=[285, 151, 215, 34], text='이동 타입 일람표', size=24, bold=1, extend=10, thr=16, dil=2),
    dict(box=[312, 223, 70, 28], text='생산', size=22, bold=1),
    dict(box=[276, 258, 48, 20], text='자금:', size=14, bold=1, align='l'),
    dict(box=[418, 258, 46, 20], text='부대:', size=14, bold=1, align='l'),
    dict(box=[262, 279, 46, 20], text='연료:', size=14, bold=1, align='l'),
    dict(box=[401, 279, 64, 20], text='보유수:', size=14, bold=1, align='l'),
] + tabs(278))
add('/system/system.afs', 14, 21, [
    dict(box=[310, 30, 195, 32], text='아군 시설 일람표', size=24, bold=1, extend=10, thr=16, dil=2),
    dict(box=[36, 62, 40, 20], text='보고', size=15, bold=1),
    dict(box=[436, 80, 34, 20], text='표시', size=15, bold=1, extend=3),
    dict(box=[325, 138, 155, 32], text='병기 일람표', size=24, bold=1, extend=10, thr=16, dil=2),
    dict(box=[216, 182, 62, 18], text='편성수:', size=14, bold=1, align='l'),
    dict(box=[312, 182, 60, 18], text='연료:', size=14, bold=1, align='l'),
    dict(box=[216, 201, 62, 18], text='내구도:', size=14, bold=1, align='l'),
    dict(box=[312, 201, 58, 18], text='이동력:', size=14, bold=1, align='l'),
    dict(box=[436, 190, 34, 20], text='표시', size=15, bold=1, extend=3),
    dict(box=[325, 246, 155, 32], text='부대 일람표', size=24, bold=1, extend=10, thr=16, dil=2),
    dict(box=[276, 297, 36, 18], text='부대', size=14, bold=1, extend=3),
    dict(box=[436, 298, 34, 20], text='표시', size=15, bold=1, extend=3),
] + tabs(305))

# ---- 지형명 아틀라스 (system.afs#12 img18) 3열, 행 간격 약 17.15px
T18 = [['빈칸', '평지', '사막', '황무지', '습지', '숲', '삼림', '언덕', '산', '산악', '다리', '호수', '여울', '바다', '심해', '설원', '눈숲', '눈삼림', '눈언덕', '설산', '눈산악'],
       ['하천', '다리', '다리'] + ['빈칸'] * 8 + ['중립 수도', '중립 도시', '중립 공장', '중립 공항', '중립 항구', '중립 정유소', '청 수도', '청 도시', '청 공장', '청 공항'],
       ['청 항구', '청 정유소', '적 수도', '적 도시', '적 공장', '적 공항', '적 항구', '적 정유소', '녹 수도', '녹 도시', '녹 공장', '녹 공항', '녹 항구', '녹 정유소',
        '황 수도', '황 도시', '황 공장', '황 공항', '황 항구', '황 정유소']]
ops = []
for c, col in enumerate(T18):
    for i, t in enumerate(col):
        y = round(i * 17.15)
        ops.append(dict(box=[c * 69 + 1, y, 67, 17], text=t, size=14, bold=1, fg=[225, 225, 225], ol=[40, 40, 40], bg='clear'))
add('/system/system.afs', 12, 18, ops)

# ---- 맵 HUD (system.afs#12)
HUD = dict(bold=1, fg=[0, 0, 0], ink='hole', dk=1, bg='vfill', fit=False, size=15, hole=True)
add('/system/system.afs', 12, 0, [dict(box=[48, 6, 38, 17], text='자금', **HUD), dict(box=[103, 6, 37, 17], text='연료', **HUD),
                                   dict(box=[158, 6, 39, 17], text='도시', **HUD)])
add('/system/system.afs', 12, 1, [dict(box=[170, 22 + 15 * i, 16, 15], text=t, size=13, bold=1, fg=[250, 250, 250], bg='mode', fgd=12000) for i, t in enumerate('전고중저지해심')])
add('/system/system.afs', 12, 2, [dict(box=[40, 47, 56, 16], text='방어율', size=15, bold=1),
                                   dict(box=[58, 82, 28, 16], text='고공', size=12, bold=1), dict(box=[98, 82, 28, 16], text='중공', size=12, bold=1),
                                   dict(box=[138, 82, 28, 16], text='저공', size=12, bold=1), dict(box=[79, 116, 24, 16], text='지상', size=11, bold=1),
                                   dict(box=[118, 116, 24, 16], text='해상', size=11, bold=1), dict(box=[156, 116, 26, 16], text='해중', size=11, bold=1)])
add('/system/system.afs', 12, 21, [dict(box=[197, 67, 40, 16], text='탑승', size=15, bold=1, fg=[40, 24, 16], bg='mode'),
                                    dict(box=[197, 91, 40, 16], text='방해', size=15, bold=1, fg=[40, 24, 16], bg='mode'),
                                    dict(box=[82, 112, 18, 16], text='연', size=15, bold=1)])
add('/system/system.afs', 12, 22, [dict(box=[3, 2 + 22 * i, 44, 19], text=t, size=16, bold=1) for i, t in enumerate(['전체', '고공', '중공', '저공', '지상', '해상', '해중'])])
add('/system/system.afs', 12, 23, [dict(box=[2, 20 + 17 * i, 14, 14], text=t, size=12, bold=1) for i, t in enumerate('방공전')])
add('/system/system.afs', 12, 25, [dict(box=[3, 2, 42, 16], text='탑승', size=15, bold=1, fg=[40, 24, 16], bg='mode', extend=2)])
add('/system/system.afs', 12, 26, [dict(box=[3, 2, 42, 16], text='방해', size=15, bold=1, fg=[40, 24, 16], bg='mode', extend=2)])

# ---- system.afs#1
L23 = dict(bold=1, fg=[225, 225, 225], align='l', fit=False, size=14, thr=14, dil=2)
add('/system/system.afs', 1, 23, [dict(box=[98, 16, 120, 26], text='부대 저장', size=22, bold=1, fg=[225, 225, 230]),
    dict(box=[23, 62, 56, 16], text='편성수:', **L23), dict(box=[118, 62, 55, 16], text='연료:', **L23), dict(box=[248, 62, 56, 16], text='가격:', **L23),
    dict(box=[23, 78, 56, 16], text='내구도:', **L23), dict(box=[118, 78, 55, 16], text='이동력:', **L23)])
add('/system/system.afs', 1, 47, [dict(box=[335, 20, 110, 28], text='무장 교체', size=22, bold=1, extend=6),
    dict(box=[211, 79, 50, 18], text='연료:', size=14, bold=1, align='l'), dict(box=[304, 79, 54, 18], text='이동력:', size=14, bold=1, align='l'),
    dict(box=[431, 79, 106, 18], text='ECM 회피력:', size=14, bold=1, align='l')])
add('/system/system.afs', 1, 28, [dict(box=[0, 2 + 24 * i, 112, 24], text=t, size=20, bold=1, italic=0.25, fit=False, fg=[220, 220, 230], ol=[30, 30, 60])
    for i, t in enumerate(['수도 점령', '도시 점령', '공장 점령', '공항 점령', '항구 점령', '정유소 점령'])])
add('/system/system.afs', 1, 43, [dict(box=[4, 2, 104, 24], text='공격 부대', size=19, bold=2, italic=0.15, fg=[245, 245, 245], ol=[150, 20, 20], bg='mode', fgd=25000, smart=False),
                                  dict(box=[2, 30, 108, 24], text='피공격 부대', size=19, bold=2, italic=0.15, fg=[245, 245, 245], ol=[150, 20, 20], bg='mode', fgd=25000, smart=False)])
add('/system/system.afs', 1, 41, [dict(box=[3, 20 + 17 * i, 14, 14], text=t, bold=1, fg=[245, 245, 245], bg='mode', fgd=20000) for i, t in enumerate('방공전')])
add('/system/system.afs', 1, 12, [dict(box=[3, 2 + round(16.5 * i), 14, 13], text=t, bold=1, fg=[245, 245, 245], bg='mode', fgd=20000) for i, t in enumerate('전고중저지해심')])
add('/system/system.afs', 1, 20, [dict(box=[3, 3 + 22 * i, 44, 16], text=t, bold=1, fg=[245, 245, 245], bg='mode', fgd=20000) for i, t in enumerate(['전체', '고공', '중공', '저공', '지상', '해상', '해중', '불명'])])

# ---- system.afs#3 설정 버튼
def btns(x, y0, per, w, h, texts, fg, size=15):
    return [dict(box=[x, y0 + per * i, w, h], text=t, size=size, bold=1, fg=fg, bg='mode', fgd=7000) for i, t in enumerate(texts)]
NAVY = [34, 34, 86]; BLUE = [24, 44, 96]
add('/system/system.afs', 3, 26, btns(16, 3, 25, 120, 19, ['화면 표시 설정', '시스템 설정', '사운드 설정', '이전 상태로', '종료'], NAVY))
add('/system/system.afs', 3, 28, btns(22, 5, 29, 112, 20, ['최대 턴 수', '난이도', '맵 이름'], BLUE))
add('/system/system.afs', 3, 31, btns(22, 5, 29, 112, 20, ['최대 턴 수', '난이도', '맵 이름'], BLUE))
add('/system/system.afs', 3, 32, btns(20, 3, 24, 112, 19, ['최대 턴 수', '난이도', '맵 이름'], NAVY))
N33 = dict(bold=1, fg=[19, 47, 104], ol=[210, 207, 206], align='l', bg='mode', fgd=9000, smart=True)
add('/system/system.afs', 3, 33, [dict(box=[5, 4, 72, 18], text='난이도', **N33), dict(box=[5, 88, 92, 18], text='플레이 가능', **N33),
                                  dict(box=[3, 107, 94, 20], text='턴 수', **N33)])
add('/system/system.afs', 3, 60, btns(16, 3, 25, 124, 19, ['참전 진영', '생산 타입국', '군사 비용', '비축 연료', '동맹 진영', '초기 설정으로', '설정 종료'], NAVY))

# ---- system.afs#3 옵션 라벨(투명 배경)
OR = dict(fg=[228, 215, 202], ol=[169, 91, 10])
PU = dict(fg=[219, 192, 134], ol=[66, 44, 75])
BL = dict(fg=[215, 222, 235], ol=[25, 45, 105])
def rows(w, texts, per=22, h=22, size=16, y0=0, sty=None, skip=()):
    out = []
    for i, t in enumerate(texts):
        if t is None: continue
        d = dict(box=[0, y0 + per * i, w, h], text=t, size=size, bold=0, align='l', bg='clear', smart=True)
        d.update(sty or PU)
        out.append(d)
    return out
add('/system/system.afs', 3, 36, rows(72, [None, '효과음', '차임']))
add('/system/system.afs', 3, 40, rows(152, ['차례 시 수도로 복귀', '현재 위치를 우선'], sty=OR))
add('/system/system.afs', 3, 41, rows(136, ['유닛 정보', '헥스 라인', '맵 이펙트', '맵 커서']))
add('/system/system.afs', 3, 42, rows(88, ['아군기 손해수', '적기 격파수', '항공 부대', '육상 부대', '함선'], size=15, sty=BL))
add('/system/system.afs', 3, 43, rows(136, ['아군 진영만 표시'], sty=OR))
add('/system/system.afs', 3, 44, [dict(box=[0, 0, 48, 22], text='승패:', size=16, bold=1, align='l', bg='clear', **BL),
                                  dict(box=[70, 0, 30, 22], text='승', size=16, bold=1, bg='clear', **BL),
                                  dict(box=[120, 0, 28, 22], text='패', size=16, bold=1, bg='clear', **BL)])
add('/system/system.afs', 3, 48, rows(152, ['컴퓨터 레벨', '전투 애니메이션']))
add('/system/system.afs', 3, 49, rows(120, ['반격 무기 선택', '보급/보충 방법', '진동 기능', '버튼 확장 기능'], size=15))
add('/system/system.afs', 3, 50, rows(120, [None, '리얼 파이트', '매번 묻기'], sty=OR))
add('/system/system.afs', 3, 51, [dict(box=[0, 1, 120, 12], text='"PlayStation 2" 전용', size=11, bold=1, align='l', bg='clear'),
                                  dict(box=[0, 13, 120, 12], text='메모리 카드(8MB)', size=11, bold=1, align='l', bg='clear')])
add('/system/system.afs', 3, 52, rows(116, ['최단 턴 수:', '생산수/전멸수'], per=24))
add('/system/system.afs', 3, 53, rows(72, [None, None, '간이 전투'], sty=OR))
add('/system/system.afs', 3, 54, rows(88, ['유닛명', '편성 기수', '수송 탑재', '고도 계층', '행동 종료', '진영명', '전투 화면']))
add('/system/system.afs', 3, 55, rows(88, ['전 진영 표시', '표시 안 함'], sty=OR))
add('/system/system.afs', 3, 56, rows(40, ['자동', '수동']))
add('/system/system.afs', 3, 57, rows(40, ['자동', '수동'], sty=OR))
add('/system/system.afs', 3, 58, rows(40, ['있음', '없음']))
add('/system/system.afs', 3, 59, rows(40, ['있음', '없음'], sty=OR))

# ---- system.afs#14 소형 라벨
def cells(x0, cw, texts, y=0, h=16, size=12, widths=None):
    out = []; x = x0
    for i, t in enumerate(texts):
        w = widths[i] if widths else cw
        if t: out.append(dict(box=[round(x) + 1, y, round(w) - 2, h], text=t, size=size, bold=1, fg=[250, 250, 250], bg='mode', fgd=12000))
        x += w
    return out
add('/system/system.afs', 14, 1, [dict(box=[x, y, 70, 18], text=t, size=14, bold=1, align='l', fg=[240, 240, 240]) for (x, y, t) in
    [(50, 7, '화면 확인'), (148, 7, '무장 정보'), (245, 7, '정렬 변경'), (50, 34, '부대 선택'), (148, 34, '병기 상세'), (245, 34, '취소')]])
add('/system/system.afs', 14, 6, [dict(box=[2, 2, 56, 28], text='배치', size=22, bold=1)])
add('/system/system.afs', 14, 26, cells(0, 18, [None, '방', '공', '전', None, None]))
add('/system/system.afs', 14, 27, cells(0, 116 / 6, ['항', '헬', '차', '병', '함', '잠']))
add('/system/system.afs', 14, 29, cells(0, 18.5, ['인', '이', '공', '방', '미', '사', '메가'], widths=[18.5] * 6 + [37]))
add('/system/system.afs', 14, 30, cells(0, 56 / 3, ['고', '중', '저']))
add('/system/system.afs', 14, 31, cells(0, 18, ['지', '해', '심', '계층'], widths=[18, 18, 18, 38]))
add('/system/system.afs', 14, 37, cells(0, 32, ['고공'], size=11))
add('/system/system.afs', 14, 82, cells(0, 64 / 3, ['시', '폭', '요']))
add('/system/system.afs', 14, 15, [dict(box=[0, 48, 40, 16], text='건재', size=13, bold=1, bg='clear'), dict(box=[0, 64, 40, 16], text='멸망', size=13, bold=1, bg='clear')])
add('/system/system.afs', 14, 44, [dict(box=[0, 1 + 18 * i, 52, 18], text=t, size=13, bold=1, bg='clear') for i, t in enumerate(['시설순', '이름순', '종류순'])])
def lab(x, y, w, h, t, size=13, **k):
    d = dict(box=[x, y, w, h], text=t, size=size, bold=1, align='l', bg='clear'); d.update(k); return d
add('/system/system.afs', 14, 50, [lab(0, 0, 116, 19, '면적 비율(%)', 15), lab(0, 19, 116, 19, '방어력(%)', 15)])
add('/system/system.afs', 14, 54, [dict(box=[3, 39, 38, 14], text='착륙', size=13, bold=1, fg=[170, 200, 240], bg='at', at=[4, 40]),
                                   dict(box=[65, 5, 38, 13], text='항공', size=13, bold=1, fg=[190, 240, 190], bg='at', at=[66, 5]),
                                   dict(box=[65, 53, 38, 13], text='헬기', size=13, bold=1, fg=[190, 240, 190], bg='at', at=[66, 53]),
                                   dict(box=[65, 77, 38, 13], text='공수', size=13, bold=1, fg=[190, 240, 190], bg='at', at=[66, 77])])
add('/system/system.afs', 14, 62, [dict(box=[38, 4 + 29 * i, 90, 20], text=t, size=16, bold=1, fg=[235, 235, 235]) for i, t in
                                   enumerate(['부대 선택', '병기 상세', '정렬 변경', '취소', '시설로 이동', '병기 상세'])])
add('/system/system.afs', 14, 65, [lab(0, 1, 48, 17, '가격:'), lab(63, 1, 66, 17, '병종:'), lab(0, 19, 48, 17, '연료:'), lab(63, 19, 66, 17, '편성수:'),
                                   lab(0, 37, 48, 17, '이동력:'), lab(63, 37, 66, 17, '탑승:'), lab(63, 55, 66, 17, '내구도:')])
add('/system/system.afs', 14, 72, [lab(0, 1, 48, 17, '가격'), lab(50, 1, 80, 17, '병종:'), lab(0, 18, 48, 17, '편성수'), lab(50, 18, 82, 17, '통상 이동력'),
                                   lab(0, 35, 48, 17, '내구도'), lab(50, 35, 82, 17, '고속 이동력'), lab(0, 52, 48, 16, '연료'), lab(50, 52, 82, 16, 'ECM 회피력')])
add('/system/system.afs', 14, 75, [lab(0, 1, 72, 17, '현존 부대'), lab(0, 18, 72, 17, '보존 부대')])
add('/system/system.afs', 14, 64, [lab(0, 16 * i, 64, 16, t, 12) for i, t in enumerate(['시설', '자금', '연료', '위험도', '주둔 부대'])])

# ---- 전투 화면 패널 (system.afs#17), 폭격/수리 (#18 img5)
add('/system/system.afs', 17, 4, [dict(box=[30, 107, 34, 18], text='기종', size=15, bold=1, fg=[30, 16, 8], bg='mode', fgd=4000),
    lab(455, 52, 57, 17, '화력', 15, fg=[240, 240, 240], bg='inpaint'), lab(455, 70, 57, 17, '명중률', 15, fg=[240, 240, 240], bg='inpaint'),
    lab(455, 88, 57, 17, '좌표', 15, fg=[240, 240, 240], bg='inpaint'), lab(455, 106, 57, 17, '방어율', 15, fg=[240, 240, 240], bg='inpaint')])
for k in (4, 5):
    pass
add('/system/system.afs', 17, 5, [dict(box=[0, 70, 12, 17], text=' ', size=12, fg=[240, 240, 240], bg='mode', fgd=20000), dict(box=[0, 106, 12, 17], text=' ', size=12, fg=[240, 240, 240], bg='mode', fgd=20000)])
add('/system/system.afs', 17, 6, [dict(box=[22, 8, 126, 26], text='공격 부대', size=21, bold=2, italic=0.15, fg=[245, 245, 245]),
                                  dict(box=[18, 42, 136, 28], text='피공격 부대', size=21, bold=2, italic=0.15, fg=[245, 245, 245])])
add('/system/system.afs', 18, 5, [dict(box=[c * 96 + 38, y, 48, 22], text=t, size=17, bold=1, fg=[245, 245, 245]) for c in (0, 1) for y, t in ((4, '폭격'), (33, '수리'))])

# ---- 미션/캠페인 브리핑 이미지 (scenario/*.afs #1 img0): 사진 캡션 4개 + 세로 제목
_CAP = {
 1: ['BLUE군 자주포', 'RED군 정찰차량', 'BLUE군 주력전차', 'RED군 자주포'],
 2: ['BLUE군 진압 부대', 'RED군 공중기동보병', 'BLUE군 주력전차 부대', 'RED군 정찰 부대'],
 3: ['BLUE군 신병기 부대', 'RED군 메르카바 전차대', 'BLUE군 정찰기', 'RED군 침공 부대'],
 4: ['YELLOW군 물자 반입 차량', 'RED군 전투공격기', 'BLUE군 대공 차량', 'RED군 공격헬기'],
 5: ['BLUE군 포병진지', 'RED군 공장 제압 부대', 'BLUE군 정찰차량', 'RED군 기동보병'],
 6: ['BLUE군 대잠초계기', '출항하는 RED군 잠수함', 'BLUE군 수송선', 'RED군 정찰기'],
 7: ['RED군 탄약 공장', 'YELLOW군 경전차', 'RED군 공격헬기', 'YELLOW군 보병'],
 8: ['출항하는 BLUE군 함대', 'RED군 대잠헬기 부대', 'BLUE군 대형 수송헬기', 'RED군 항공모함'],
 9: ['BLUE군 기습 부대', 'RED군 69식 전차', 'BLUE군 자주포', 'RED군 수도 방위대'],
 10: ['BLUE군 자주포 차량', 'RED군 T-80 전차대', 'BLUE군 F-35A', 'RED군 국경 수비 부대'],
 11: ['BLUE군 전투공격기 부대', 'RED군 T-80 전차대', 'YELLOW군 방위 전차 부대', 'RED군 전투공격기 부대'],
 12: ['BLUE군 신형 공격헬기', 'RED군 대공포격 진지', 'BLUE군 대잠초계기', None],
 13: ['행방불명된 합동 조사대', 'GREEN군 포격 진지', 'RED군 공격 차량 부대', 'GREEN군 주력전차'],
 14: ['대부호 사설군 공격대', '석유왕 사설군 점령 부대', '대부호 사설군 특수부대', '석유왕 사설군 포격 진지'],
 15: ['BLUE군 정찰 부대', 'RED군 포병진지', 'BLUE군 자주포', 'RED군 보병전투차'],
 16: ['BLUE군 공격헬기 부대', 'RED군 포격 진지', '국제연합 감찰단', 'RED군 구축전차'],
 17: ['BLUE군 수색대', 'RED군 자주포', '쫓기는 BLUE군 특수부대', 'RED군 자주대공미사일'],
 18: ['BLUE군 공격 함대', 'RED군 대잠헬기', 'BLUE군 상륙함', 'GREEN군 보급함'],
 19: ['BLUE군 특수부대', 'RED군 구축전차', '반란군 정찰차량', 'RED군 자주포'],
 20: ['BLUE군 수송함', 'RED군 보병전투차', 'BLUE군 정찰차량', 'RED군 해협 수비 함대'],
 21: ['RED군 공수 부대', 'YELLOW군 수송헬기', 'RED군 정찰 부대', 'YELLOW군 공격헬기'],
 22: ['BLUE군 수송함', 'RED군 포격 진지', 'BLUE군 정찰기', '출항하는 RED군 수비 함대'],
 23: ['BLUE군 대잠헬기', 'YELLOW군 선행 상륙 부대', 'BLUE군 상륙함', 'RED군 레오파르트 2'],
 24: ['BLUE군 AC-130U', '산중에 숨은 포병진지', 'YELLOW군 보병 부대', 'RED군 보병전투차'],
 25: ['BLUE군 침공 부대', '혁명군 병사', 'YELLOW군 침공 부대', 'RED군 수도 방위대'],
}
_CAMT = ['퍼스트 배틀필드', '졸업', '보스포루스를 넘어', '키프로스의 눈물', '성전을 수행하는 자들', '겨울의 도래', '큰 하구의 들판', '눈 진창 속에서',
         '사막의 눈', '다섯 화구호', '네덜란드', '바스노르망디', '비엘코폴스카', '「닻을 올리는 출구」 작전', '「닻을 올리는 입구」 작전',
         '노크 온 백도어', '헤센', '뵈머발트']
_SCET = ['신병 훈련', '적 거점을 제압하라', '전장으로 가는 긴 다리', '저편의 적을 쳐라', '남국 자위대', '수면 아래의 적에 맞서라', '밀림의 요새',
         '버밀리언 제도 공략 작전', '난류와 한류', '국경 분쟁', '열사의 공방', '바다의 괴물', '로스트 월드', '대부호와 석유왕', '눈과 포탄',
         '색적에 목숨 건 사나이들', '빙하로 사라진 장교', '적 보급부대를 쳐라', '크림슨 섬의 반란', '스칼렛 해협 돌파 작전', '노려진 소국',
         '요새 도시를 공격하라', '물가의 결사부대', '참호', '혁명의 날']
_CAPBOX = [(0, 150, 192, 18), (194, 150, 190, 18), (0, 345, 192, 18), (194, 345, 190, 18)]
def _title_extent(name):
    import os, imgpatch
    import afs as _afs
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vfs', 'scenario', name)
    a = open(p, 'rb').read(); o, s_ = _afs.parse(a)[1]
    im = imgpatch.to_image(imgpatch.load(a[o:o + s_], 0)); px = im.load()
    bg = px[405, 20]; ys = [y for y in range(0, 372) if any(sum(abs(a - b) for a, b in zip(px[x, y][:3], bg[:3])) > 120 for x in range(390, 422))]
    return (min(ys), max(ys)) if ys else (95, 240)
def _scen(name, caps, title):
    ops = []
    for b, t in zip(_CAPBOX, caps):
        if t: ops.append(dict(box=list(b), text=t, size=13, bold=1, fg=[235, 235, 235], bg='mode', fgd=20000))
    y0, y1 = _title_extent(name)
    n = len(title.replace(' ', '')) + title.count(' ') * 0.4
    ch = min(22, (y1 - y0 + 2) / max(n, 1))
    ops.append(dict(box=[387, max(0, y0 - 2), 38, y1 - y0 + 5], text=' ', size=12, fg=[250, 250, 250], bg='at', at=[430, 20]))
    ops.append(dict(box=[388, max(0, y0 - 2), 34, y1 - y0 + 5], text=title, size=22, bold=1, rot=1, rotfit=1, fg=[250, 250, 250], bg='none', ol=[20, 20, 20]))
    add('/scenario/%s' % name, 1, 0, ops)
for i in range(18): _scen('cam%02d.afs' % (i + 1), _CAP[i + 1], _CAMT[i])
for i in range(25): _scen('sce%02d.afs' % (i + 1), _CAP[i + 1], _SCET[i])

# ---- 작전 지령서 / 승리 조건 라벨 (system.afs#21)
add('/system/system.afs', 21, 2, [dict(box=[21, 15, 104, 23], text='작전 지령서', size=19, bold=1, fg=[24, 22, 18], thr=14)])
add('/system/system.afs', 21, 5, [dict(box=[34, 17, 84, 24], text='승리 조건', size=19, bold=1, fg=[24, 22, 18], thr=14)])

# ---- 승리 메시지 / 설정 / 튜토리얼 부품
WO = dict(fg=[250, 250, 250], ol=[10, 10, 10], bg='clear', bold=2, smart=True)
add('/system/endparts.afs', 0, 0, [dict(box=[146, 2, 74, 42], text='군이', size=34, align='l', **WO), dict(box=[226, 2, 96, 42], text='군에게', size=34, align='l', **WO),
    dict(box=[146, 43, 240, 44], text='승리했습니다.', size=34, **WO),
    dict(box=[2, 177, 420, 42], text='제한 턴 수를 초과했습니다.', size=32, fg=[255, 200, 60], ol=[10, 10, 10], bg='clear', bold=2, smart=True)])
def _dbtn(afsp, ent, img, y0, y1, t, xr):
    x0, a, x1, b = _rowspan(afsp, ent, img, y0, y1, thr=150, dark=True, xr=xr)
    return dict(box=[x0 - 1, a - 1, x1 - x0 + 2, b - a + 2], text=t, bold=1, fg=[28, 29, 33], bg='mode', fgd=9000)
add('/system/setting.afs', 0, 1, [_dbtn('/system/setting.afs', 0, 1, 57, 73, '이전 상태로', (22, 138)), _dbtn('/system/setting.afs', 0, 1, 83, 99, '종료', (22, 138))])
add('/system/setting.afs', 0, 2, rows(72, ['스테레오', '모노럴'], per=21, h=21, sty=dict(fg=[227, 214, 201], ol=[169, 91, 13])))
add('/system/setting.afs', 0, 3, rows(72, ['수평', '수직'], sty=dict(fg=[210, 207, 206], ol=[20, 47, 104], bold=0)))
add('/system/setting.afs', 0, 10, [dict(box=[24, 1 + 21 * i, 156, 20], text=t, size=16, bold=1, align='l', bg='clear', fg=[216, 197, 156], ol=[66, 45, 75]) for i, t in enumerate(
    ['사운드 모드', 'MUSIC 볼륨', 'SE 볼륨', '사운드 테스트', '버튼 설정', '진동', '감마값', '밝기', '콘트라스트', '위치'])])
add('/system/tutorial.afs', 0, 0, [dict(box=[87, 116, 36, 18], text='중단', size=15, bold=1, bg='clear'),
    dict(box=[21, 160, 110, 18], text='해 보자', size=15, bold=1, align='l', bg='clear'),
    dict(box=[21, 179, 110, 18], text='다음으로', size=15, bold=1, align='l', bg='clear'),
    dict(box=[21, 198, 110, 18], text='메뉴로 돌아가기', size=15, bold=1, align='l', bg='clear')])

# ---- 지형 타일 라벨(#14 img13), 진영 상황 버튼(#14 img33), 정렬 라벨(#14 img63/66)
R1 = ['도로', '다리', '평지', '사막', '황무지', '습지', '숲', '삼림', '언덕', '산', '산악', '하천', '호수', '여울']
R2 = ['바다', '심해', '설원', '눈숲', '눈삼림', '눈언덕', '설산', '눈산악', '수도', '도시', '공장', '공항', '항구', '정유소']
ops = []
for r, L in enumerate((R1, R2)):
    for i, t in enumerate(L):
        x = round(4 + i * 26.3); y = 4 + r * 40
        ops.append(dict(box=[x, y, 24, 33], text=t, size=11 if len(t) == 3 else (13 if len(t) == 2 else 14), bold=1, vert=1,
                        fg=[235, 235, 245], bg='at', at=[3, 20 + r * 40]))
add('/system/system.afs', 14, 13, ops)
add('/system/system.afs', 14, 33, [dict(box=[8, round(2 + 24.6 * i), 92, 21], text=t, size=15, bold=1, fg=[30, 20, 10], bg='mode', fgd=6000) for i, t in enumerate(
    ['플레이어', '상태', '자금', '연료', '도시 수', '공장 수', '공항 수', '항구 수', '정유소 수', '수입', '연료 생산', '동맹'])])
add('/system/system.afs', 14, 63, [lab(0, 16 * i, 48, 16, t, 12, fg=[170, 180, 230]) for i, t in
    enumerate(['병기명', '편성', '연료', None, '상태', None, '종별', '병기명', '가격', '생산']) if t is not None])
add('/system/system.afs', 14, 66, [lab(0, 16 * i, 48, 16, t, 12, fg=[170, 180, 230]) for i, t in enumerate(
    ['이름순', '종류순', '편성순', '연료순', 'Lv순', '계층순', '상태순', '종별순', '이름순', '가격순', '생산순', '종류순', '자금순', '연료순', '위험순', '부대순'])])

# ---- 맵 에디터 (system/mapeditor.afs #0)
ME = '/system/mapeditor.afs'
def mbtn(x, ys, w, texts, h=20, size=17, fg=None):
    return [dict(box=[x + 2, y + 2, w - 4, h - 4], text=t, size=size, bold=1, fg=(fg or [230, 230, 230]), bg='mode', fgd=9000, fit=False)
            for y, t in zip(ys, texts)]
EDT = ['진영 설정', '프리뷰', '라인/ON', '세이브', '로드', '에디터 종료']
add(ME, 0, 1, [dict(box=[36, 5, 156, 26], text='프리뷰 종료', size=18, bold=1, align='l')])
add(ME, 0, 2, [dict(box=[58, 252, 22, 20], text='방', size=15, bold=1, fg=[230, 230, 230], bg='at', at=[100, 262]),
               dict(box=[8, 285, 42, 22], text='시설', size=16, bold=1, fg=[230, 230, 230], bg='at', at=[60, 290])])
add(ME, 0, 3, mbtn_auto(ME, 0, 3, [44, 79, 114, 149, 184, 219], EDT, 22))
add(ME, 0, 6, mbtn_auto(ME, 0, 6, [25 * i for i in range(8)], EDT + ['라인/OFF', '라인/OFF'], 25))
add(ME, 0, 7, mbtn_auto(ME, 0, 7, [0, 26], ['유저 맵', '게임 맵'], 26))
add(ME, 0, 8, mbtn_auto(ME, 0, 8, [25 * i for i in range(6)], EDT, 25))
add(ME, 0, 9, mbtn_auto(ME, 0, 9, [0], ['라인/OFF'], 26))
add(ME, 0, 10, mbtn_auto(ME, 0, 10, [0], ['라인/OFF'], 26))
add(ME, 0, 15, [lab(0, 16 * i, 72, 16, t, 13, fg=[30, 30, 30], align='c') for i, t in enumerate(['펜', '라인', '박스', '페인트', '복사', '도로', '하천', '지우개'])])
add(ME, 0, 17, mbtn_auto(ME, 0, 17, [0, 26], ['유저 맵', '게임 맵'], 26))
add(ME, 0, 18, mbtn_auto(ME, 0, 18, [36, 70], ['유저 맵', '게임 맵'], 30))
add(ME, 0, 19, [dict(box=[x0 - 2, y - 2, x1 - x0 + 4, y1 - y + 4], text=t, bold=1, fg=[225, 225, 225], smart=True) for t, (x0, y, x1, y1) in zip(['진영 상황 일람표', '지형 효과 일람표', '이동 타입 일람표', '병기 일람표'], [_rowspan(ME, 0, 19, yy, yy + 26, thr=500) for yy in (6, 44, 82, 120)])])
add(ME, 0, 14, [dict(box=[1, 1 + 16 * i, 70, 15], text=t, bold=1, fg=[225, 225, 225], bg='clear') for i, t in enumerate(['녹 정유소', '황 수도', '황 도시', '황 공장', '황 공항', '황 항구', '황 정유소'])])
C13 = [['빈칸', '평지', '사막', '황무지', '습지', '숲', '삼림', '언덕', '산', '산악', '다리'],
       ['호수', '여울', '바다', '심해', '설원', '눈숲', '눈삼림', '눈언덕', '설산', '눈산악', '하천'],
       ['다리', '다리'] + ['빈칸'] * 8 + ['중립 수도'],
       ['중립 도시', '중립 공장', '중립 공항', '중립 항구', '중립 정유소', '청 수도', '청 도시', '청 공장', '청 공항', '청 항구', '청 정유소'],
       ['적 수도', '적 도시', '적 공장', '적 공항', '적 항구', '적 정유소', '녹 수도', '녹 도시', '녹 공장', '녹 공항', '녹 항구']]
add(ME, 0, 13, [dict(box=[round(c * 70.4) + 1, 1 + i * 16, 68, 15], text=t, bold=1, fg=[225, 225, 225], bg='clear') for c, col in enumerate(C13) for i, t in enumerate(col)])
add('/system/result.afs', 0, 0, [dict(box=[120, 186, 218, 56], text='종합 평가', size=44, bold=2, fg=[250, 250, 250], ol=[120, 10, 10], bg='clear')])
def _sbtn(y0, y1, t):
    x0, a, x1, b = _rowspan('/system/setting.afs', 0, 0, y0, y1, thr=200, dark=True, xr=(30, 150))
    return dict(box=[x0 - 1, a - 1, x1 - x0 + 2, b - a + 2], text=t, bold=1, fg=[40, 30, 40], pad=1, smart=True)
add('/system/setting.afs', 0, 0, [_sbtn(311, 324, '이전 상태로'), _sbtn(341, 354, '종료')])

# ---- 모드 프레임 (system.afs#3 img1~4)
def fb(x, y, w, t, size=14, fg=NAVY, h=17):
    return dict(box=[x, y, w, h], text=t, size=size, bold=1, fg=fg, bg='mode', fgd=7000)
M1 = dict(bold=1, fg=[30, 50, 120], ol=[235, 240, 250], align='l', fit=False, size=14, bg='right', smart=True)
add('/system/system.afs', 3, 1, [dict(box=[391, 91 + 21 * i, 112, 19], text=t, **M1) for i, t in
    enumerate(['담당 진영', '생산 타입국', '군사 비용', '비축 연료', '동맹 진영', '턴 수'])] +
    [dict(box=[33, 306, 82, 20], text='합계 :', **M1), dict(box=[33, 332, 82, 20], text='빈 용량 :', **M1)])
add('/system/system.afs', 3, 2, [fb(26, 87 + 30 * i, 120, t) for i, t in enumerate(['화면 표시 설정', '시스템 설정', '사운드 설정'])] +
    [fb(26, 308, 120, '이전 상태로'), fb(26, 338, 120, '종료')])
add('/system/system.afs', 3, 3, [fb(26, 87 + 30 * i, 120, t) for i, t in enumerate(['참전 진영', '생산 타입국', '군사 비용', '비축 연료', '동맹 진영'])] +
    [fb(26, 308, 120, '초기 설정으로'), fb(26, 338, 120, '설정 종료')])
add('/system/system.afs', 3, 4, [fb(34, 213, 82, '슬롯 1', fg=[240, 240, 250], h=16), fb(34, 299, 82, '슬롯 2', fg=[240, 240, 250], h=16)])
SV = dict(bold=1, fg=[235, 235, 245], ol=[30, 30, 70], bg='at')
add('/system/system.afs', 3, 78, [dict(box=[96, 24, 104, 20], text='세이브 데이터', size=15, at=[20, 30], **SV)])
add('/system/system.afs', 3, 79, [dict(box=[6, 2, 120, 22], text='맵 데이터', size=17, at=[3, 12], **SV)])
add('/system/system.afs', 3, 81, [dict(box=[128, 0, 124, 20], text='세이브 데이터', size=13, at=[20, 8], **SV), dict(box=[88, 40, 60, 17], text='빈 용량', size=13, at=[20, 48], **SV)])

# ---- 유닛 정보 화면 (#14)
ops = []
for r, L in enumerate((R1, R2)):
    for i, t in enumerate(L):
        x = round(1 + i * 21.7); y = 1 + r * 33
        ops.append(dict(box=[x, y, 20, 31], text=t, size=10 if len(t) == 3 else (11 if len(t) == 2 else 13), bold=1, vert=1,
                        fg=[225, 225, 235], bg='at', at=[x + 18, y + 1]))
add('/system/system.afs', 14, 71, ops)
CH = dict(bold=1, fg=[200, 240, 200], bg='mode', fgd=15000)
add('/system/system.afs', 14, 68, [dict(box=[2, round(1 + 17.1 * i), 20, 15], text=t, size=12, **CH) for i, t in enumerate('함V헬중차경보호불')])
add('/system/system.afs', 14, 69, [dict(box=[2, 1 + 17 * i, 28, 15], text=t, size=12 if len(t) < 2 else 11, **CH) for i, t in enumerate(
    ['스', '방', '미', 'M', '변', '보', '점전', '점', '재', '공L', '공M', '공H', '수', 'V', '없음'])])
MV = ['항공(고/중공)', '항공(저공)', '항공(초저공)', '헬기(중공)', '헬기(저공)', '헬기(초저공)', '무한궤도A', '무한궤도B', '무한궤도C', '무한궤도D', '무한궤도E',
      '차륜A', '차륜B', '차륜C', '차륜D', '차륜E', '보병', '함선A', '함선B', '상륙함A', '상륙함B', '잠수함A(부상)', '잠수함B(부상)', '잠수함A(잠항)', '잠수함B(잠항)']
add('/system/system.afs', 14, 57, [dict(box=[0, round(18.96 * i), 116, 19], text=t, size=13, bold=1, fg=[30, 24, 16], bg='clear') for i, t in enumerate(MV)])
for k, t in zip(range(37, 44), ['고공', '고공', '중공', '저공', '지상', '해상', '해중']):
    pass
for k, t in zip(range(38, 44), ['중공', '저공', '지상', '해상', '해중', '탑재']):
    add('/system/system.afs', 14, k, cells(0, 32, [t], size=11))

# ---- 합류/무장 교체 (#1)
W1 = dict(bold=1, fg=[235, 235, 240], align='l')
add('/system/system.afs', 1, 29, [dict(box=[50, 4, 70, 20], text='합류 결정', size=15, **W1), dict(box=[160, 4, 108, 20], text='상대 쪽으로 이동', size=15, **W1),
                                  dict(box=[305, 4, 140, 20], text='대상 부대 변경', size=15, **W1), dict(box=[468, 4, 80, 20], text='취소', size=15, **W1)])
add('/system/system.afs', 1, 30, [dict(box=[19, 20, 56, 18], text='합류원', size=16, bold=1, fg=[30, 50, 100], bg='left', fit=False),
                                  dict(box=[489, 20, 57, 18], text='합류처', size=16, bold=1, fg=[30, 50, 100], bg='left', fit=False)])
add('/system/system.afs', 1, 49, [dict(box=[40, 5, 74, 18], text='장비 결정', size=16, **W1), dict(box=[177, 5, 74, 18], text='병기 상세', size=16, **W1),
                                  dict(box=[309, 5, 84, 18], text='취소', size=16, **W1)])
add('/system/system.afs', 1, 4, [dict(box=[16, 3, 58, 16], text='장비 선택', bold=1, fg=[210, 185, 170], ol=[60, 20, 5], bg='mode', fgd=12000, smart=True)])
add('/system/system.afs', 23, 0, [dict(box=[70, 112, 116, 24], text='시나리오 선택', size=18, bold=1, fg=[24, 22, 18], thr=14)])
add('/system/system.afs', 14, 78, [dict(box=[x, 4, w, 19], text=t, size=16, bold=1, fg=[235, 235, 240], align='l', bg='mode', fgd=15000) for x, w, t in
    ((34, 70, '생산 결정'), (130, 74, '병기 상세'), (224, 80, '취소'))])

# ---- 타이틀 로고 위 한글 자막 (원본 비침 없이 덧씀)
for _e in (0, 1):
    add('/bg/bg01_title.afs', _e, 0, [dict(box=[150, 14, 340, 24], text='대전략 VII 익시드', size=21, bold=2,
                                            fg=[255, 236, 160], ol=[40, 30, 10], bg='none')])

# ---- 무장 교체 하단 무기 성능 바 (#1 img1)
WP = dict(bold=1, fg=[225, 225, 225])
add('/system/system.afs', 1, 1, [dict(box=[14, 14, 118, 17], text='무기 성능', size=16, bg='mode', fgd=9000, fit=False, smart=False, **WP),
    dict(box=[243, 3, 54, 17], text='명중률', size=14, bg='at', at=[243, 8], fit=False, **WP), dict(box=[422, 3, 76, 17], text='사정거리', size=14, bg='at', at=[420, 8], fit=False, **WP),
    dict(box=[152, 24, 32, 16], text='화력', size=14, **WP)] +
    [dict(box=[x + 1, 24, 16, 15], text=t, size=13, bg='mode', fgd=9000, fit=(t != '헬'), **WP) for x, t in zip((193, 220, 247, 274, 301, 328, 361, 388, 415, 442, 469, 496), '항헬차병함잠고중저지해심')] +
    [dict(box=[527, 24, 30, 15], text='계층', size=13, bg='mode', fgd=9000, **WP)])
add('/system/system.afs', 14, 23, [dict(box=[x, 2, w, 15], text=t, size=12, bold=1, fg=[150, 220, 150]) for x, w, t in
    ((167, 20, '공'), (195, 40, '폭격'), (239, 16, '요'))])

# ---- 세이브 용량 표시(#3 img30), 유닛 정보 헤더(#1 img31), 전투 정보 패널(#1 img46)
NV = dict(bold=1, fg=[24, 40, 90], ol=[230, 235, 240])
add('/system/system.afs', 3, 30, [dict(box=[8, 46, 80, 20], text='합계 :', size=15, align='l', fit=False, bg='at', at=[100, 55], **NV),
                                   dict(box=[8, 68, 80, 21], text='빈 용량 :', size=15, align='l', fit=False, bg='at', at=[100, 78], **NV)])
add('/system/system.afs', 1, 31, [dict(box=[72, 6, 38, 14], text='연료:', size=13, bold=1, fg=[220, 220, 220], align='l')])
B46 = dict(bold=1, fg=[230, 230, 230], bg='mode', fgd=15000)
add('/system/system.afs', 1, 46, [dict(box=[16, 65, 32, 17], text='화력', **B46), dict(box=[118, 65, 50, 17], text='명중률', **B46),
                                  dict(box=[70, 87, 19, 15], text='연', **B46),
                                  dict(box=[72, 270, 32, 17], text='화력', **B46), dict(box=[174, 270, 50, 17], text='명중률', **B46),
                                  dict(box=[127, 292, 17, 17], text='연', **B46)])

# ---- 스태프 크레디트: 회사명·가나 표기 인명만 한글 (한자 인명은 원문 유지). 영역은 원문 실측
CR = dict(bold=1, fg=[255, 255, 255], ol=[0, 0, 0], bg='at', at=[2, 75])
add('/system/staff.afs', 0, 14, [dict(box=[140, 30, 304, 40], text='주식회사 신기원사', align='r', **CR)])
add('/system/staff.afs', 0, 13, [dict(box=[28, 30, 432, 40], text='유한회사 하이퍼소닉', align='l', **CR),
                                 dict(box=[236, 82, 220, 38], text='고다마  사토미', align='r', **CR),
                                 dict(box=[131, 139, 322, 37], text='야마모토  히로후미', align='r', **CR)])


# ---- 잔재 정밀 정리 (원문 글자색 실측 기반)
def _ink(key, img, inks, fg=None, tol=2500, fit=None):
    for _sp in SPECS.get(key, []):
        if _sp['img'] != img: continue
        for _op in _sp['ops']:
            if not _op.get('text', '').strip(): continue
            _op.update(smart=True, inks=inks, inktol=tol, bg='inpaint')
            if fg: _op['fg'] = fg
            if fit is not None: _op['fit'] = fit
_ink(('/system/system.afs', 12), 2, [(189, 189, 189)], fg=[189, 189, 189], tol=3000)
_ink(('/system/system.afs', 12), 21, [(10, 10, 9)], fg=[10, 10, 9], tol=1500)
_ink(('/system/system.afs', 14), 62, [(214, 214, 214)], fg=[214, 214, 214], tol=4000)
_ink(('/system/system.afs', 14), 72, [(214, 214, 214), (172, 173, 177)], fg=[214, 214, 214], tol=3000)
_ink(('/system/system.afs', 14), 82, [(214, 214, 214)], fg=[214, 214, 214], tol=4000)
_ink(('/system/system.afs', 18), 5, [(255, 255, 255)], fg=[255, 255, 255], tol=9000)
for _sp in SPECS[('/system/system.afs', 12)]:
    if _sp['img'] == 21:
        _sp['ops'][2].update(inks=[(214, 214, 214), (124, 124, 124)], inktol=2500, fg=[214, 214, 214])
for _sp in SPECS[('/system/system.afs', 14)]:
    if _sp['img'] == 62:
        _sp['ops'][4].update(box=[33, 121, 90, 18], fit=False, size=15)
_ink(('/system/system.afs', 14), 33, [(29, 19, 0)], fg=[29, 19, 0], tol=2500)
_ink(('/system/system.afs', 14), 23, [(142, 204, 157)], fg=[142, 204, 157], tol=3000)
_ink(('/system/system.afs', 14), 1, [(214, 214, 214)], fg=[214, 214, 214], tol=4000)
_ink(('/system/tutorial.afs', 0), 0, [(214, 214, 214)], fg=[214, 214, 214], tol=4000)
SPECS[('/system/system.afs', 14)] = [sp for sp in SPECS[('/system/system.afs', 14)] if sp['img'] != 23]
add('/system/system.afs', 14, 23, [dict(box=[x, 3, 28, 14], text=t, bold=1, fg=[142, 204, 157], bg=[57, 57, 56], fit=False, size=12)
                                   for x, t in ((163, '공'), (194, '폭격'), (225, '요'))])
SPECS[('/system/system.afs', 14)] = [sp for sp in SPECS[('/system/system.afs', 14)] if sp['img'] != 33]
_R33 = [(5, 19, 8, 79), (29, 43, 29, 61), (54, 68, 29, 61), (80, 94, 29, 61), (104, 118, 21, 70), (129, 143, 21, 70), (154, 168, 21, 70),
        (179, 193, 29, 61), (205, 219, 12, 78), (229, 243, 29, 61), (255, 269, 12, 78), (280, 294, 29, 61)]
_T33 = ['플레이어', '상태', '자금', '연료', '도시 수', '공장 수', '공항 수', '항구 수', '정유소 수', '수입', '연료 생산', '동맹']
add('/system/system.afs', 14, 33, [dict(box=[5, a, 83, b - a + 1], text=t, bold=1, fg=[29, 19, 0], smart=True, inks=[(29, 19, 0)], inktol=2500, pad=0, fit=False, size=14)
                                   for (a, b, x0, x1), t in zip(_R33, _T33)])
