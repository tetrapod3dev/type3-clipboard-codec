# TYPE3 연구 작업 지침

한국어로 소통한다. VND 판독과 비교는 코덱에서, Windows 창 조회와 열기는 `typeedit-controller`에서 수행한다. 파일 분석만 요청받으면 TypeEdit을 열지 않는다.

## 사본 준비

저장소 루트에서 아래 두 경로 중 하나만 사용한다. 두 방법 모두 오프라인이며 TypeEdit을 실행하지 않는다.

- 연구 CLI가 있는 작업 환경에서는 `python -m research.typeedit_lab stage --help`에 `--controller`가 보이면 `python -m research.typeedit_lab stage --controller <확인한-VND>`를 사용한다. 형식을 검증하고 고유 사본을 바로 만든다.
- 이미 준비된 사본 쌍은 `python -m research.controller_stage local/diagnostics/lab-xxxxxxxx/trial.vnd`로 전달한다. xxxxxxxx는 실제 폴더의 소문자·숫자·밑줄 8자리다. 동일한 before.vnd와 trial.vnd를 보존하고 고유 이름의 사본을 한 번 생성한다. 이 경로는 파일 내용의 일치만 검사하므로 출처와 형식을 확인한 시험 자료에만 사용한다.

## JSON 결과 사용

`result.controller`의 명령 배열을 저장소 루트에서 그대로 실행한다. 인접 제어기 가상환경이 없으면 PATH에서 `typeedit-ctl`을 찾는다. 설치되지 않았으면 열기를 보류한다.

1. `list` 결과가 verified이고 candidates가 비어 있으며 열기가 요청 범위일 때만 현재 환경에 `env`를 병합하고 `open_once`를 한 번 호출한다.
2. 최대 120초를 기다린다. 종료 코드 3, 실패, 시간 초과, 응답 유실 시 열기를 반복하지 않는다. 상태는 `list`로 다시 확인한다. 제목과 응답만으로 편집하지 않는다.
3. 활성 대상과 작업별 준비가 확인된 경우에만 승인된 실험을 진행한다. 저장 후 같은 결과의 `compare_after_save`로 비교한다. 연구 CLI가 없으면 이 값은 null이다. 원본과 before, 기존 창과 문서, 업무용 플러그인을 변경하지 않는다. NC 출력과 장비 전송을 자동화하지 않는다.

사본과 경로가 담긴 로그는 local/에만 두고 Git에 추가하지 않는다. 연구를 이어갈 때는 작업 폴더에 있는 연구 색인과 실험별 기록을 우선한다. 제어기 연동은 `python -m pytest tests/unit/test_controller_stage.py`로 검증한다.
