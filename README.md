# 개인정보 점검·마스킹 앱 — 처음 쓰는 분을 위한 안내

이 폴더는 앱의 소스입니다. 앱 자체는 `dist/pii_masker.html` 파일 하나이며, 더블클릭하면 브라우저(Edge, Chrome)에서 열립니다.

## 0. 준비물 (처음 한 번만)
1. **VS Code** (이미 설치하셨음)
2. **Node.js** (LTS 버전): https://nodejs.org 에서 설치
3. **Python 3**: https://www.python.org 에서 설치 (설치 화면에서 "Add python.exe to PATH"를 꼭 체크)
※ 기관 PC에서 설치가 막혀 있으면 정보화 담당 부서에 문의해야 합니다.

## 1. 폴더 열기
VS Code → 파일 → 폴더 열기 → 이 폴더(`proj`)를 선택합니다.

## 2. 라이브러리 내려받기 (처음 한 번만)
VS Code 맨 위 메뉴 `터미널 → 새 터미널`을 열고 아래를 입력한 뒤 Enter:
```
npm install
```
(`node_modules` 폴더가 생기면 성공입니다. 인터넷이 필요합니다.)

## 3. 앱 만들기
같은 터미널에서:
```
python build.py
```
`dist/pii_masker.html` 파일이 새로 만들어지면 성공입니다. 소스(`src/` 안의 파일)를 고칠 때마다 다시 실행합니다.

## 4. 시험 돌려 보기 (선택)
```
pip install playwright
playwright install chromium
cd tests
python e2e_pdf2.py
python e2e_hx.py hw4.hwpx 결과.hwpx
```

## 5. Claude에게 이어서 시키기
VS Code의 Claude 확장을 열고 이렇게 말하면 됩니다.
> "CLAUDE.md를 읽고 이 프로젝트를 파악해 줘. 그다음 ○○를 고쳐 줘."

`CLAUDE.md`에 지금까지의 결정과 한계가 정리되어 있어 같은 맥락으로 이어갈 수 있습니다.

## 6. 폴더 설명
| 이름 | 설명 |
|---|---|
| `src/` | 앱 소스 (여기를 고칩니다) |
| `build.py` | 소스를 합쳐 앱 파일을 만드는 프로그램 |
| `dist/` | 만들어진 앱 (`pii_masker.html`) |
| `tests/` | 가상 샘플 파일과 시험 프로그램 |
| `CLAUDE.md` | Claude가 읽는 프로젝트 설명 |
