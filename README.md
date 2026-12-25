# Dew Forecast — Classroom Window Condensation Prediction & Ventilation Alert

> **Language / 언어**: [English](#-english-documentation) | [한국어](#-한국어-문서)

---

## 🇺🇸 English Documentation

### 1. Overview

**Dew Forecast** (`교실 창문 결로 예측 및 환기 알림 프로그램`) is a Python CLI application designed to predict condensation risk on classroom windows and provide immediate ventilation guidance.

> **Language Note:** This system's interactive CLI interface, prompts, analysis reports, and source code comments are built in **Korean (`한국어`)**, tailored for Korean classrooms and the Korea Meteorological Administration (KMA) grid system.

By combining **real-time outdoor weather data** (via OpenStreetMap Nominatim + Korea Meteorological Administration API) with **indoor classroom temperature, humidity, and window insulation type**, the program calculates the **indoor dew point ($T_d$)** and **estimated window surface temperature ($T_w$)**, then classifies the risk into three levels (`[위험] Danger`, `[주의] Caution`, `[안전] Safe`) with Windows audio alerts.

---

### 2. Key Features

- **Automatic Location Search & KMA Grid Conversion**
  - Searches any school, landmark, or address via the **OpenStreetMap Nominatim API** (defaults to `치동고등학교` / Chidong High School if left blank).
  - Converts WGS84 latitude/longitude into Korea Meteorological Administration (KMA) Lambert Conformal Conic (LCC) grid coordinates `(nx, ny)`.
- **Real-Time KMA Ultra-Short-Term Weather Observation**
  - Queries KMA `getUltraSrtNcst` API (`T1H`: temperature °C, `REH`: relative humidity %).
  - Automatically determines the latest valid `base_date` and `base_time` based on KMA's 40-minute hourly publication schedule.
  - Supports `KMA_SERVICE_KEY` from environment variables, `.env`, or interactive prompt.
- **Automatic Fallback & Manual Weather Mode**
  - Users can directly choose `[2] Manual Outdoor Weather Input` or seamlessly fall back to manual input if the API key is missing or network/API requests fail.
- **Condensation Physics & 3 Window Insulation Types**
  - Calculates indoor dew point ($T_d$) using the Magnus formula and window surface temperature ($T_w$) using thermal transfer factors.
  - Supports 3 window types: Single-pane (`0.85`), Double-pane (`0.55`), and Low-E coated (`0.35`).
- **3-Level Risk Assessment & Windows Audio Alerts**
  - Classifies risk as **Danger** (`Tw <= Td`), **Caution** (`0 < Tw - Td <= 2.0`), or **Safe** (`Tw - Td > 2.0`).
  - Plays distinct Windows notification sounds via `winsound` (skipped gracefully on non-Windows platforms).
  - Includes an interactive re-measurement loop (`[1] Exit`, `[2] Re-measure`).

---

### 3. Verified Local Environment & Versions

Tested and verified on the following local machine environment:

| Component | Version / Details |
| :--- | :--- |
| **Operating System** | Microsoft Windows 11 Pro (`10.0.26200`, 64-bit) |
| **Python** | `3.13.9` |
| **Git** | `2.56.1.windows.2` |
| **Third-Party Library** | `requests 2.34.2` |
| **HTTP Sub-dependencies** | `urllib3 2.7.0`, `certifi 2026.4.22`, `charset-normalizer 3.4.7`, `idna 3.15` |
| **Python Standard Library** | `sys`, `os`, `math`, `datetime`, `urllib.parse`, `time`, `winsound` (Windows only) |

---

### 4. Project Structure

```text
dew-forecast/
├── main.py          # Main interactive CLI application (475 lines)
├── test.py          # Windows sound alert (winsound) test script (8 lines)
├── .env.example     # Template for KMA_SERVICE_KEY environment variable
├── .gitignore       # Ignores .env*, __pycache__/, virtualenvs, IDE files
├── assets/          # Local execution screenshots
│   ├── 01_live_kma_danger.png
│   ├── 02_manual_caution.png
│   └── 03_manual_safe.png
└── README.md        # Bilingual documentation (English & Korean)
```

---

### 5. Calculation Logic & Risk Criteria

#### 5.1 Indoor Dew Point ($T_d$) — Magnus Formula
$$
\alpha = \frac{a \cdot T_{in}}{b + T_{in}} + \ln\left(\frac{RH_{in}}{100}\right), \quad T_d = \frac{b \cdot \alpha}{a - \alpha}
$$
where $a = 17.27$, $b = 237.7$, $T_{in}$ is indoor temperature (°C), and $RH_{in}$ is indoor relative humidity (%).

#### 5.2 Window Surface Temperature ($T_w$)
$$
T_w = T_{in} - (T_{in} - T_{out}) \times \text{factor}
$$

| Option | Window Type (Korean) | Description | Transfer Factor (`factor`) |
| :---: | :--- | :--- | :---: |
| `[1]` | 일반 단판 유리 (Single-Pane Glass) | Poor insulation | `0.85` |
| `[2]` | 일반 복층 이중창 (Double-Pane Window) | Moderate insulation (Default) | `0.55` |
| `[3]` | 로이(Low-E) 코팅 단열창 (Low-E Coated) | High insulation | `0.35` |

#### 5.3 Condensation Risk Thresholds ($\Delta T = T_w - T_d$)

| Level | Condition | Meaning | Recommended Action | Windows Alert (`winsound`) |
| :--- | :--- | :--- | :--- | :--- |
| **`[위험]` Danger** | $T_w \le T_d$ | Condensation occurring | Open windows immediately for 10-min cross-ventilation | 3x `Beep(1200 Hz, 250 ms)` |
| **`[주의]` Caution** | $0 < T_w - T_d \le 2.0^\circ\text{C}$ | Approaching dew point | Light ventilation recommended during break | `MB_ICONEXCLAMATION` |
| **`[안전]` Safe** | $T_w - T_d > 2.0^\circ\text{C}$ | No condensation risk | Maintain current comfortable state | `MB_ICONASTERISK` |

---

### 6. Installation & How to Run

#### Step 1. Clone the repository
```bash
git clone https://github.com/downloades/dew-forecast.git
cd dew-forecast
```

#### Step 2. Install dependency
```bash
pip install requests
```

#### Step 3. Configure KMA API Key (Optional for Manual Mode)
1. Obtain a **Short-Term Forecast Inquiry Service** (`기상청_단기예보 ((구)_동네예보) 조회서비스`) key from [data.go.kr](https://www.data.go.kr/).
2. Copy `.env.example` to `.env` and add your key:
   ```env
   KMA_SERVICE_KEY=your_api_key_here
   ```
   > **Note:** Even without an API key, you can press `Enter` at the key prompt or choose option `[2]` to use Manual Outdoor Weather Input mode.

#### Step 4. Run the program
```bash
python main.py
```

#### (Optional) Test Windows Audio Alerts
```bash
python test.py
```

---

### 7. Local Execution Screenshots

#### 7.1 Live KMA API Mode — `[위험]` (Danger)
Searching `치동고등학교` via OpenStreetMap (`nx=62, ny=119`), fetching live KMA weather (`-5.8°C / 56.0%`), and evaluating a double-pane window (`factor=0.55`) at `20.0°C / 50.0%` indoor conditions (`Td = 9.3°C`, `Tw = 5.8°C`, `Tw - Td = -3.4°C`):

![Live KMA API Danger Screenshot](assets/01_live_kma_danger.png)

#### 7.2 Manual Input Mode — `[주의]` (Caution)
Manual outdoor weather (`2.5°C / 65.0%`) with double-pane window (`factor=0.55`) and `20.0°C / 50.0%` indoor conditions (`Td = 9.3°C`, `Tw = 10.4°C`, `Tw - Td = +1.1°C`):

![Manual Mode Caution Screenshot](assets/02_manual_caution.png)

#### 7.3 Low-E Window & Re-measurement Menu — `[안전]` (Safe)
Manual outdoor weather (`0.0°C / 70.0%`) with Low-E coated window (`factor=0.35`) and `20.0°C / 50.0%` indoor conditions (`Td = 9.3°C`, `Tw = 13.0°C`, `Tw - Td = +3.7°C`), followed by the exit/re-measure menu:

![Low-E Window Safe Screenshot](assets/03_manual_safe.png)

> *Note: Documentation and execution screenshots were prepared with the assistance of Google Antigravity.*

---
---

## 🇰🇷 한국어 문서

### 1. 프로젝트 개요

**Dew Forecast (교실 창문 결로 예측 및 환기 알림 프로그램)**는 교실 창문의 결로 발생 위험도를 계산하고, 상황에 맞는 즉각적인 환기 행동 요령을 안내하는 Python CLI 프로그램입니다.

> **언어 안내:** 이 시스템의 모든 CLI 메뉴, 입력 안내, 분석 리포트 출력 및 소스 코드 주석은 **한국어**로 제작되었습니다.

**OpenStreetMap 위치 검색 + 기상청 초단기실황 실시간 API**로 가져온 실외 기상 데이터(또는 수동 입력 값)와 **교실 실내 온도·습도·창호 단열 계수**를 결합하여 **실내 이슬점($T_d$)**과 **창문 표면온도($T_w$)**를 계산합니다. 계산 결과를 바탕으로 `[위험]`, `[주의]`, `[안전]` 3단계 판정 리포트와 Windows 알림음을 제공합니다.

---

### 2. 주요 기능

- **장소/주소 자동 검색 및 기상청 격자 좌표 변환**
  - **OpenStreetMap Nominatim API**를 통해 학교·장소·주소를 검색합니다. (빈 입력 시 기본값: `치동고등학교`)
  - 검색된 위도/경도를 기상청 단기예보 격자 좌표 `(nx, ny)`로 자동 변환합니다 (Lambert Conformal Conic 투영법).
- **기상청 초단기실황 실시간 날씨 조회**
  - 기상청 `getUltraSrtNcst` API에서 실외 기온(`T1H`)과 상대습도(`REH`)를 실시간으로 수신합니다.
  - 매시 40분 발표 기준(`get_base_datetime()`)에 맞춰 가장 최신 관측 시각(`base_date`, `base_time`)을 자동 계산합니다.
  - `KMA_SERVICE_KEY`를 시스템 환경 변수, `.env` 파일, 또는 실행 중 직접 입력으로 불러옵니다.
- **수동 입력 모드 및 자동 폴백(Fallback)**
  - 처음부터 `[2] 외기 날씨(기온, 습도) 직접 입력`을 선택하거나, API 키 미설정/네트워크 오류 시 자동으로 수동 입력 모드로 전환됩니다.
- **마그누스 공식 기반 이슬점 및 창문 표면온도 계산**
  - 실내 온습도로 이슬점($T_d$)을, 실내외 온도 차이와 창호 단열 계수로 창문 표면온도($T_w$)를 산출합니다.
  - 일반 단판 유리(`0.85`), 일반 복층 이중창(`0.55`), 로이(Low-E) 코팅 단열창(`0.35`) 3종을 지원합니다.
- **3단계 결로 위험도 판정 및 Windows 알림음**
  - `[위험]` (`Tw <= Td`), `[주의]` (`0 < Tw - Td <= 2.0`), `[안전]` (`Tw - Td > 2.0`) 판정과 구체적인 환기 요령을 출력합니다.
  - `winsound` 모듈로 위험 단계별 경고음을 재생하며(비-Windows 환경에서는 오류 없이 건너뜀), 재측정 루프를 지원합니다.

---

### 3. 검증된 로컬 실행 환경 및 버전 정보

실제 로컬 PC에서 실행 및 검증을 완료한 환경 정보입니다.

| 항목 | 버전 / 상세 사양 |
| :--- | :--- |
| **운영체제 (OS)** | Microsoft Windows 11 Pro (`10.0.26200`, 64비트) |
| **Python 버전** | `3.13.9` |
| **Git 버전** | `2.56.1.windows.2` |
| **외부 패키지** | `requests 2.34.2` |
| **HTTP 하위 의존성** | `urllib3 2.7.0`, `certifi 2026.4.22`, `charset-normalizer 3.4.7`, `idna 3.15` |
| **Python 표준 라이브러리** | `sys`, `os`, `math`, `datetime`, `urllib.parse`, `time`, `winsound` (Windows 전용) |

---

### 4. 프로젝트 구조

```text
dew-forecast/
├── main.py          # 메인 대화형 CLI 프로그램 (475줄)
├── test.py          # Windows 알림음(winsound) 단독 테스트 스크립트 (8줄)
├── .env.example     # 기상청 API 키(KMA_SERVICE_KEY) 설정 예시 파일
├── .gitignore       # .env*, __pycache__/, 가상환경, IDE 설정 파일 제외
├── assets/          # 로컬 실행 스크린샷 이미지 폴더
│   ├── 01_live_kma_danger.png
│   ├── 02_manual_caution.png
│   └── 03_manual_safe.png
└── README.md        # 영문 및 한국어 통합 설명서
```

---

### 5. 계산 원리 및 판정 기준

#### 5.1 실내 이슬점 ($T_d$) — 마그누스(Magnus) 공식
$$
\alpha = \frac{a \cdot T_{in}}{b + T_{in}} + \ln\left(\frac{RH_{in}}{100}\right), \quad T_d = \frac{b \cdot \alpha}{a - \alpha}
$$
($a = 17.27$, $b = 237.7$, $T_{in}$: 실내 온도 °C, $RH_{in}$: 실내 상대습도 %)

#### 5.2 창문 표면온도 ($T_w$)
$$
T_w = T_{in} - (T_{in} - T_{out}) \times \text{factor}
$$

| 번호 | 창호 종류 | 단열 수준 | 열전달 계수 (`factor`) |
| :---: | :--- | :--- | :---: |
| `[1]` | 일반 단판 유리 | 단열 취약 | `0.85` |
| `[2]` | 일반 복층 이중창 | 단열 보통 (기본값) | `0.55` |
| `[3]` | 로이(Low-E) 코팅 단열창 | 단열 우수 | `0.35` |

#### 5.3 결로 위험도 판정 기준 ($\Delta T = T_w - T_d$)

| 판정 등급 | 판정 조건 | 상태 설명 | 권장 행동 요령 | Windows 알림음 (`winsound`) |
| :--- | :--- | :--- | :--- | :--- |
| **`[위험]`** | $T_w \le T_d$ | 결로 발생! 창문 표면에 물방울 맺힘 | 즉시 창문을 열어 10분간 맞통풍 환기 | `1200 Hz` 비프음 3회 (`250ms`) |
| **`[주의]`** | $0 < T_w - T_d \le 2.0^\circ\text{C}$ | 표면온도가 이슬점에 근접 | 쉬는 시간에 가벼운 환기 권장 | `MB_ICONEXCLAMATION` |
| **`[안전]`** | $T_w - T_d > 2.0^\circ\text{C}$ | 물방울이 맺히지 않는 정상 상태 | 쾌적한 상태 유지 | `MB_ICONASTERISK` |

---

### 6. 설치 및 실행 방법

#### 1단계. 저장소 클론
```bash
git clone https://github.com/downloades/dew-forecast.git
cd dew-forecast
```

#### 2단계. 필수 패키지 설치
```bash
pip install requests
```

#### 3단계. 기상청 API 키 설정 (수동 입력 모드만 사용할 경우 생략 가능)
1. [공공데이터포털(data.go.kr)](https://www.data.go.kr/)에서 **기상청 단기예보 조회서비스** 일반 인증키를 발급받습니다.
2. `.env.example`을 복사해 `.env` 파일을 만들고 인증키를 입력합니다.
   ```env
   KMA_SERVICE_KEY=여기에_발급받은_인증키_입력
   ```
   > **참고:** 인증키가 없어도 실행 시 위치 설정에서 `[2] 외기 날씨 직접 입력`을 선택하거나 인증키 입력에서 `Enter`를 누르면 수동 모드로 정상 동작합니다.

#### 4단계. 프로그램 실행
```bash
python main.py
```

#### (선택) Windows 알림음 테스트
```bash
python test.py
```

---

### 7. 로컬 실행 화면 (스크린샷)

#### 7.1 실시간 기상청 API 연동 모드 — `[위험]` 판정 예시
OpenStreetMap으로 `치동고등학교`(`nx=62, ny=119`)를 검색한 뒤 기상청 실시간 날씨(`-5.8°C / 56.0%`)를 수신하고, 실내 `20.0°C / 50.0%` 및 일반 복층 이중창(`0.55`) 조건으로 분석한 결과입니다 (`Td = 9.3°C`, `Tw = 5.8°C`, `Tw - Td = -3.4°C`).

![실시간 기상청 API 위험 판정 화면](assets/01_live_kma_danger.png)

#### 7.2 외기 날씨 수동 입력 모드 — `[주의]` 판정 예시
실외 날씨를 수동으로 `2.5°C / 65.0%` 입력하고, 실내 `20.0°C / 50.0%` 및 일반 복층 이중창(`0.55`) 조건으로 분석한 결과입니다 (`Td = 9.3°C`, `Tw = 10.4°C`, `Tw - Td = +1.1°C`).

![수동 입력 주의 판정 화면](assets/02_manual_caution.png)

#### 7.3 로이(Low-E) 창호 및 종료/재측정 메뉴 — `[안전]` 판정 예시
실외 `0.0°C / 70.0%`, 실내 `20.0°C / 50.0%` 조건에서 로이(Low-E) 코팅 단열창(`0.35`)을 선택했을 때 `[안전]` 판정이 나오는 화면과 하단 재측정/종료 메뉴입니다 (`Td = 9.3°C`, `Tw = 13.0°C`, `Tw - Td = +3.7°C`).

![로이 창호 안전 판정 화면](assets/03_manual_safe.png)

> *참고: 이 문서(README)와 실행 스크린샷 정리는 Google Antigravity의 도움을 받아 작성되었습니다.*
