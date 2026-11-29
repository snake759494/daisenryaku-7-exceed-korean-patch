# 재빌드

준비물: Python 3(Pillow, numpy, opencv-python, capstone), 원본 ISO, NanumSquare Neo 글꼴 파일, xdelta3.

```powershell
python tools/extract_originals.py 'D:\path\Daisenryaku VII - Exceed (Japan).iso'
python work/tools/extract_all.py         # 번역 단위 재추출(선택, 이미 work/trans 에 있음)
$env:DS7_FONTS = 'D:\path\fonts'         # NanumSquareNeo-*.ttf 폴더
$env:DS7_ROOT  = 'D:\path'               # 원본 ISO 가 있는 폴더, 결과 [KR].iso 도 여기에 생김
python work/tools/build_patch.py
xdelta3 -f -e -0 -S none -s 'Daisenryaku VII - Exceed (Japan).iso' 'Daisenryaku VII - Exceed (Japan) [KR].iso' Daisenryaku_VII_Exceed_KO_v1.0.xdelta
```

`build_patch.py` 순서: 번역 로드 → 사용 한글로 글꼴 서브셋 생성 → VFS 텍스트 기록(문단 자동 줄바꿈) → 이미지 173장 패치 → 실행파일 패치 → VFS 재배치·ISO 기록.
번역 검사: `python work/tools/check_out.py 00 01 ... 19`. 이미지 전수 비교: `python work/tools/audit.py`.
