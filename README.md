# SUBLY 3.1 — 구독료 분석 및 절약 관리 앱

Python·Streamlit 기반 기말 과제. 구독 등록/관리, SQLite 저장, CSV 가져오기, Pandas·Plotly 시각화, 결제 일정, 절약 시뮬레이션, OpenAI API 리포트 기능을 포함합니다.

## Streamlit Community Cloud
- GitHub 저장소 루트에 `app.py`, `requirements.txt`와 나머지 Python 파일, `samples/`를 올립니다.
- 앱의 진입점(Main file path)은 `app.py`입니다.
- OpenAI API를 쓰려면 Streamlit Community Cloud의 앱 설정 > Secrets에서 **본인의** `OPENAI_API_KEY`와 필요시 `OPENAI_MODEL`을 따로 설정해야 합니다. **절대 GitHub 저장소에 키를 올리지 마세요.**
- `subly.db`는 서버 실행 시 새로 생성됩니다. Community Cloud의 로컬 파일은 재시작·재배포 시 유지되지 않을 수 있습니다. 따라서 발표에는 샘플 CSV를 이용한 시연이 적절합니다.
- 이 앱은 공개 배포 시 여러 사용자가 같은 서버 내 SQLite DB를 공유할 수 있으므로 개인 소비 내역을 넣지 말고 가상 데이터로만 시연하세요.

## 예시 파일
- `samples/sample_payments.csv`: 과거 결제 기록 실습용
- `samples/sample_subscriptions.csv`: 구독 등록 실습용

## 로컬 실행
`python -m pip install -r requirements.txt`
`python -m streamlit run app.py`
