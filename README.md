# 대전략 VII 익시드 PS2 한글패치

PS2 일본판 **大戦略VII エクシード (SLPS-25464)**용 비공식 한국어 패치입니다. 실행파일의 메뉴·시스템·튜토리얼 문자열, 병기·지형·이동 타입 데이터, 맵·미션·캠페인 설명문과 작전 지령서, 메뉴·버튼·일람표 등 UI 이미지 173장을 한국어로 표시하도록 글꼴과 데이터를 수정했습니다. 현재 배포판은 **v1.0 (2026-11-29)**입니다.

[패치 다운로드](https://github.com/snake759494/daisenryaku-7-exceed-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 **Daisenryaku_VII_Exceed_KO_v1.0.xdelta 하나**입니다. 저장소에는 제작 소스·번역·검증 자료를 공개합니다. 원본 및 완성 ISO, 추출한 실행파일·아카이브·이미지, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다. GitHub 가 자동 생성하는 Source code ZIP/TAR 는 저장소 소스의 압축본이며 게임 파일이 아닙니다.

## 게임 소개 및 대상 버전

「대전략 VII 익시드」는 시스템소프트 알파가 2006년 PS2로 낸 현대전 헥스 전략 시뮬레이션입니다. BLUE·RED 등의 진영으로 미국·러시아·중국·일본·유럽 각국의 현대 병기 450여 종을 운용하며, 미션 25개, 캠페인 18개 시나리오, 맵 130개의 프리플레이, 맵 에디터, 튜토리얼을 갖추고 있습니다. 전투 시 병기끼리 맞붙는 「리얼 파이트」 연출이 특징입니다.

이 패치는 **PS2 일본판 SLPS-25464** 에만 적용합니다. PC판이나 다른 「대전략」 작품용이 아닙니다. 파일 이름보다 아래 크기와 해시가 일치하는지가 중요합니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 게임 ID | SLPS-25464 |
| 원본 형식 | 수정되지 않은 일본판 ISO (2,048 바이트 섹터) |
| 원본 크기 | 1,349,517,312 바이트 |
| **원본 MD5** | `cecb94960f0585da2a0f73b43768d942` |
| 원본 SHA-256 | `207ebb00b16d80eb4c87e97195fcba5f0c31acc2f36f6cede0e971cb59326709` |
| xdelta 파일 크기 | 1,530,040 바이트 |
| xdelta SHA-256 | `e1b374c1dad5c93cdf74b6bffe96f24ddab391da83a7028468bc112ab79ab0c4` |
| 적용 결과 ISO 크기 | 1,349,517,312 바이트 (원본과 같음) |
| 적용 결과 ISO SHA-256 | `72d7d2a83e227a7a39d9d267b3dd07f6ef32365e555d720591191e0e9eb5823f` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 ISO 에 덧씌우지 말고 항상 위 원본에 적용하세요.

## 패치 적용 방법

### Windows 에서 원본 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\Daisenryaku VII - Exceed (Japan).iso'
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Daisenryaku VII - Exceed (Japan).iso'
```

위 표와 다르면 적용을 중단하고 원본 버전 및 파일 상태를 확인하세요. CHD·CSO·BIN/CUE 를 ISO 처럼 이름만 바꿔서는 사용할 수 없습니다.

### xdelta UI 사용

1. 릴리즈에서 `Daisenryaku_VII_Exceed_KO_v1.0.xdelta` 를 받습니다.
2. xdelta3 패치를 지원하는 도구의 **Apply Patch** 기능을 엽니다.
3. **Patch** 에 xdelta 파일, **Source File** 에 해시가 일치하는 원본 ISO 를 선택합니다.
4. **Output File** 에 원본과 다른 새 파일명, 예를 들어 `Daisenryaku VII - Exceed (Korean v1.0).iso` 를 지정합니다.
5. 적용 완료 후 결과 ISO 의 SHA-256 을 위 표와 비교합니다.

xdelta 는 2차 압축 없이 만들었습니다. 외부 도구 실행 파일은 이 릴리즈에 포함하지 않습니다. xdelta 자체의 소스와 배포 안내는 [공식 프로젝트](https://github.com/jmacd/xdelta)를 참고하세요.

### 명령줄 사용

```powershell
.\xdelta3.exe -d -s '.\Daisenryaku VII - Exceed (Japan).iso' '.\Daisenryaku_VII_Exceed_KO_v1.0.xdelta' '.\Daisenryaku VII - Exceed (Korean v1.0).iso'
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Daisenryaku VII - Exceed (Korean v1.0).iso'
```

원본·패치·결과의 해시를 자동 검사하는 자체 도구도 제공합니다. Python 3 과 xdelta3 실행 파일을 준비한 뒤 저장소 루트에서 다음처럼 사용합니다.

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Daisenryaku VII - Exceed (Japan).iso' --patch '.\Daisenryaku_VII_Exceed_KO_v1.0.xdelta' --output '.\Daisenryaku VII - Exceed (Korean v1.0).iso'
```

이 도구는 기존 출력 파일을 덮어쓰지 않습니다. 패치 적용 실패나 결과 해시 불일치 시 성공으로 처리하지 않습니다.

### PCSX2 에서 실행

게임을 완전히 종료한 뒤 새 ISO 를 여세요. 패치판은 실행파일의 메모리 배치(문자열 세그먼트, 힙 시작 주소)가 원본과 다르므로 **원본판의 세이브 스테이트를 불러오지 마세요.** 이어 하기는 게임 안 메모리카드 저장으로 하세요. 처음 실행할 때 메모리카드가 포맷되어 있지 않으면 게임 안에서 포맷 여부를 묻습니다.

## 작업 내용과 범위

| 구분 | 작업량 및 내용 |
| --- | --- |
| 실행파일 텍스트 | 일본어 문자열 878종. 메뉴·옵션·확인창·메모리카드 메시지·튜토리얼 설명·일람표 항목·AI 사고 표시 등. 851종은 제자리에, 원문보다 긴 61종은 같은 주소 창 안의 빈 공간이나 새로 붙인 세그먼트로 옮기고 참조를 고침 |
| 게임 데이터 | 병기 450종·무장 175종·지형 62종·이동 타입 26종·시설 6종·병과 표시 96종의 이름(`data/*.dat` 고정 길이 레코드) |
| 맵·시나리오 | 맵 130개와 미션·캠페인 43개의 맵 이름·진영명·해설문, 시나리오 43개의 작전 지령서와 승리 조건, 튜토리얼 맵, 데모 데이터. 문단은 원문 줄 폭에 맞춰 다시 줄바꿈 |
| UI 이미지 173장 | 커맨드 버튼, 맵 HUD, 지형명 아틀라스, 일람표 제목·탭, 병기 상세·이동표, 무장 교체·합류·생산 화면, 설정·옵션 라벨, 모드 화면, 승리 문구, 종합 평가, 맵 에디터, 튜토리얼, 미션/캠페인 브리핑 사진 설명과 세로 제목, 타이틀 로고 위 한글 자막, 스태프 크레디트 회사명 |
| 글꼴 | 게임 글꼴(16×18, 4bpp 16단계)의 한자 칸을 비우고 실제로 쓰는 한글 860자를 NanumSquare Neo 로 그려 넣음. 가나·전각 영숫자·기호는 유지 |
| 번역하지 않은 것 | 원래 영문인 이미지(MISSION COMPLETE, 메뉴 제목 등), 오프닝 동영상, 음성, 스태프 크레디트의 한자 인명, 디버그용 문자열 |

번역 규칙과 용어집은 [translation/conventions.md](translation/conventions.md)에 있습니다. 대역표 전체는 `translation/*.tsv` 에 있습니다.

## 검증 범위와 제한

- 원본 ISO → xdelta → 결과 ISO 의 바이트 단위 일치.
- 번역문 전체에 대해 바이트 상한·서식 지정자·허용 문자(KS X 1001 한글, 게임 글꼴의 기호) 자동 검사 오류 0.
- 이미지 517장을 전부 덤프해 원문이 남은 이미지를 찾았고, 한글을 넣은 173장은 원본 글자 픽셀을 색 단위로 찾아 지운 뒤 원본 글자 영역에 맞춰 다시 그림. 원본·패치 비교 이미지로 전수 확인.
- PCSX2 에서 타이틀, 미션·캠페인·프리플레이 시작, 브리핑, 맵 화면, 커맨드, 각종 일람표, 병기 상세, 생산, 실전 전투, 적 턴, 미션·캠페인 실패, 세이브 확인창, 옵션, 맵 에디터, 튜토리얼 화면을 확인.

**정식 승리 뒤의 결과·평가 화면, 캠페인 엔딩, 실기 PS2 검증은 하지 않았습니다.** 해당 화면의 문장과 이미지는 번역해 넣었지만 게임 안에서 직접 보지 못했습니다.

오류 제보에는 패치 버전, 결과 ISO SHA-256, PCSX2 버전, 화면·재현 순서와 스크린샷을 적어 주세요. 게임 ISO 나 추출 바이너리는 이슈에 첨부하지 마세요.

## 저장소 구성 및 권리

- `work/`: 빌드 소스. VFS·AFS 파서(`vfs.py`, `afs.py`), 문자 스캐너, 실행파일 문자열·참조 분석 결과(`elf_scan.json`).
- `work/tools/`: 추출(`extract_all.py`, `elfscan.py`), 글꼴 빌더(`mkfont.py`), 실행파일 패처(`elf_patch.py`), 이미지 패처와 사양(`tnkd.py`, `imgpatch.py`, `imgspecs.py`), ISO 빌더(`isobuild.py`), 전체 빌드(`build_patch.py`), 검사 도구(`check_out.py`, `audit.py`, `residue.py`).
- `work/trans/`: 번역 단위(`units.json`), 적용 위치(`sites.json`), 번역 결과(`out_*.json`), 번역 지침(`GUIDE.md`).
- `translation/`: 사람이 읽는 대역표 TSV 와 표기 규칙.
- `tools/`: 배포 패치 적용(`apply_release.py`), 원본 ISO 추출(`extract_originals.py`).
- `validation/`: 빌드 로그와 검증 기록. 게임 바이너리는 제외.
- `docs/`, `LICENSES/`: 기술 설명, 재빌드 절차, 글꼴 출처 및 라이선스.

원작 게임의 권리는 각 권리자에게 있습니다. 이 프로젝트는 공식 한국어판이 아니며 시스템소프트 알파의 공식 지원·승인을 뜻하지 않습니다. 게임 안 한글 글꼴과 이미지의 한국어는 NanumSquare Neo(SIL OFL 1.1)로 만들었습니다. 글꼴 파일과 외부 도구는 각각의 라이선스를 따르며 재배포하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
