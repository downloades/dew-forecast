import sys
import os
import math
import datetime
import urllib.parse
import requests

# 윈도우 한글 깨짐 방지
if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if sys.stdin and hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 윈도우 알림음 모듈
try:
    import winsound
    import time
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

# 기상청 초단기실황 API 주소
API_URL = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtNcst"

# 창호 종류별 단열 계수 (factor)
WINDOW_TYPES = {
    1: {"name": "일반 단판 유리", "desc": "단열 취약", "factor": 0.85},
    2: {"name": "일반 복층 이중창", "desc": "단열 보통", "factor": 0.55},
    3: {"name": "로이(Low-E) 코팅 단열창", "desc": "단열 우수", "factor": 0.35},
}

# API 키 읽어오기 (환경변수 또는 .env)
API_KEY = os.getenv("KMA_SERVICE_KEY", "").strip()

if not API_KEY and os.path.exists(".env"):
    try:
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("KMA_SERVICE_KEY="):
                    API_KEY = line.split("=", 1)[1].strip().strip("'\"")
                    break
    except Exception:
        pass


# API 키가 없으면 직접 입력받기
def get_valid_api_key():
    global API_KEY
    if not API_KEY:
        print("\n[안내] 기상청 API 인증키(KMA_SERVICE_KEY)가 없습니다.")
        user_key = input(">> 인증키를 입력하세요 (엔터 시 수동 입력 모드): ").strip()
        if user_key:
            API_KEY = user_key
    return API_KEY


# 위경도를 기상청 격자 좌표(nx, ny)로 변환
def convert_latlon_to_grid(lat, lon):
    RE = 6371.00877
    GRID = 5.0
    SLAT1 = 30.0
    SLAT2 = 60.0
    OLON = 126.0
    OLAT = 38.0
    XO = 43
    YO = 136

    degrad = math.pi / 180.0
    re = RE / GRID
    slat1 = SLAT1 * degrad
    slat2 = SLAT2 * degrad
    olon = OLON * degrad
    olat = OLAT * degrad

    sn = math.tan(math.pi * 0.25 + slat2 * 0.5) / math.tan(math.pi * 0.25 + slat1 * 0.5)
    sn = math.log(math.cos(slat1) / math.cos(slat2)) / math.log(sn)
    sf = math.tan(math.pi * 0.25 + slat1 * 0.5)
    sf = (math.pow(sf, sn) * math.cos(slat1)) / sn
    ro = math.tan(math.pi * 0.25 + olat * 0.5)
    ro = (re * sf) / math.pow(ro, sn)

    ra = math.tan(math.pi * 0.25 + lat * degrad * 0.5)
    ra = (re * sf) / math.pow(ra, sn)
    theta = lon * degrad - olon
    if theta > math.pi:
        theta -= 2.0 * math.pi
    if theta < -math.pi:
        theta += 2.0 * math.pi
    theta *= sn

    nx = int(math.floor(ra * math.sin(theta) + XO + 0.5))
    ny = int(math.floor(ro - ra * math.cos(theta) + YO + 0.5))
    return nx, ny


# OpenStreetMap Nominatim으로 장소/주소 검색
def search_location_nominatim():
    print("\n[장소/주소 검색]")
    query = input(">> 검색할 장소/주소 입력 [기본값: 치동고등학교]: ").strip()
    if not query:
        query = "치동고등학교"

    print(f"'{query}' 위치 검색 중...")
    headers = {"User-Agent": "chidong-dew-forecast/1.0 (student project)"}
    params = {"q": query, "format": "json", "addressdetails": 1, "limit": 1}

    try:
        res = requests.get("https://nominatim.openstreetmap.org/search", params=params, headers=headers, timeout=5).json()
        if not res:
            print(f"'{query}'에 대한 검색 결과를 찾을 수 없습니다.")
            return None

        item = res[0]
        lat = float(item["lat"])
        lon = float(item["lon"])
        display_name = item.get("display_name", "")
        addr = item.get("address", {})

        country = addr.get("country", "")
        province = addr.get("province") or addr.get("state") or addr.get("city", "")
        city = addr.get("city") or addr.get("county") or addr.get("district", "")
        road = addr.get("road") or addr.get("quarter") or addr.get("suburb", "")

        print("\n" + "-" * 48)
        print("[검색된 위치 정보]")
        print(f"  * 전체 주소 : {display_name}")
        detail_parts = [p for p in [country, province, city, road] if p]
        if detail_parts:
            print(f"  * 세부 주소 : {' > '.join(detail_parts)}")
        print(f"  * 위도/경도 : 위도 {lat:.4f}, 경도 {lon:.4f}")
        print("-" * 48)

        while True:
            confirm = input(">> 이 위치가 맞습니까? (Y/n) [기본값: Y]: ").strip().lower()
            if confirm in ["", "y", "yes"]:
                nx, ny = convert_latlon_to_grid(lat, lon)
                short_name = city if city else (province if province else query)
                loc_name = f"{query} ({short_name}, 위도 {lat:.2f}, 경도 {lon:.2f})"
                print(f"[위치 확정] {loc_name} -> nx={nx}, ny={ny}")
                return nx, ny, loc_name
            elif confirm in ["n", "no"]:
                print("위치 설정을 취소하고 메뉴로 돌아갑니다.")
                return None
            else:
                print("'Y' 또는 'N'을 입력해주세요.")

    except Exception as e:
        print(f"위치 검색 중 오류 발생: {e}")
        return None


# 위치 설정 메뉴 ([1] 주소 검색, [2] 직접 입력)
def get_location_coordinates():
    while True:
        print("\n[위치 설정]")
        print("  [1] 장소/주소 직접 검색 (OpenStreetMap) [기본값]")
        print("  [2] 외기 날씨(기온, 습도) 직접 입력")

        choice = input(">> 번호 선택 (1 또는 2) [기본값: 1]: ").strip()

        if choice in ["1", ""]:
            result = search_location_nominatim()
            if result is not None:
                return result

        elif choice == "2":
            print("[위치 설정] 외기 날씨 직접 입력 모드로 진행합니다.")
            return None, None, "수동 직접 입력"

        else:
            print("1 또는 2를 입력해주세요.")


# 매시 40분 기준으로 기상청 발표 시간 계산
def get_base_datetime():
    now = datetime.datetime.now()
    if now.minute < 40:
        target = now - datetime.timedelta(hours=1)
    else:
        target = now

    base_date = target.strftime("%Y%m%d")
    base_time = target.strftime("%H00")
    return base_date, base_time


# 기상청 초단기실황 API 호출해서 기온, 습도 가져오기
def fetch_weather_from_kma(nx, ny):
    key = get_valid_api_key()
    if not key:
        raise ValueError("API 키가 없습니다.")

    base_date, base_time = get_base_datetime()
    decoded_key = urllib.parse.unquote(key)

    params = {
        "serviceKey": decoded_key,
        "pageNo": "1",
        "numOfRows": "10",
        "dataType": "JSON",
        "base_date": base_date,
        "base_time": base_time,
        "nx": nx,
        "ny": ny,
    }

    res = requests.get(API_URL, params=params, timeout=5)
    res.raise_for_status()

    data = res.json()
    header = data.get("response", {}).get("header", {})
    code = header.get("resultCode")
    msg = header.get("resultMsg", "")

    if code != "00":
        raise ValueError(f"기상청 응답 오류 [{code}]: {msg}")

    items = data.get("response", {}).get("body", {}).get("items", {}).get("item", [])
    t1h, reh = None, None

    for item in items:
        cat = item.get("category")
        val = item.get("obsrValue")
        if cat == "T1H":
            t1h = float(val)
        elif cat == "REH":
            reh = float(val)

    if t1h is None or reh is None:
        raise ValueError("기온 또는 습도 데이터가 없습니다.")

    return t1h, reh, base_date, base_time


# 바깥 날씨 직접 입력받기
def manual_weather_input():
    print("\n[외기 날씨 직접 입력]")

    while True:
        raw = input(">> 실외 기온(°C) 입력 [기본값: 5.0]: ").strip()
        if not raw:
            t_out = 5.0
            break
        try:
            t_out = float(raw)
            break
        except ValueError:
            print("숫자로 입력해주세요. (예: 3.5)")

    while True:
        raw = input(">> 실외 상대습도(%) 입력 [기본값: 60.0]: ").strip()
        if not raw:
            rh_out = 60.0
            break
        try:
            rh_out = float(raw)
            if 0.0 <= rh_out <= 100.0:
                break
            print("습도는 0에서 100 사이로 입력해주세요.")
        except ValueError:
            print("숫자로 입력해주세요. (예: 60)")

    return t_out, rh_out, "외기 날씨 수동 입력"


# 바깥 날씨 가져오기 (오류 나면 수동 입력으로 전환)
def get_outdoor_weather(nx, ny, loc_name):
    if nx is None or ny is None:
        return manual_weather_input()

    print(f"\n기상청 날씨 조회 중... ({loc_name})")
    try:
        t_out, rh_out, b_date, b_time = fetch_weather_from_kma(nx, ny)
        print(f"[수신 성공] 실외 기온 {t_out:.1f}°C / 실외 습도 {rh_out:.1f}% (관측시각: {b_date} {b_time})")
        return t_out, rh_out, f"기상청 실시간 관측 ({b_date} {b_time})"
    except Exception as e:
        print(f"[안내] 기상청 연결 실패 ({e}) -> 직접 입력 모드로 전환합니다.")
        return manual_weather_input()


# 마그누스 공식으로 실내 이슬점(Td) 계산
def calculate_dew_point(t_in, rh_in):
    a = 17.27
    b = 237.7
    safe_rh = max(rh_in, 0.01)

    alpha = ((a * t_in) / (b + t_in)) + math.log(safe_rh / 100.0)
    td = (b * alpha) / (a - alpha)
    return td


# 창문 표면 온도 계산 (Tw = T_in - (T_in - T_out) * factor)
def calculate_window_temp(t_in, t_out, factor):
    return t_in - (t_in - t_out) * factor


# 이슬점과 창문 온도로 위험도 판정
def evaluate_condensation(tw, td):
    diff = tw - td

    if tw <= td:
        level = "위험"
        action = "즉시 창문을 열어 10분간 맞통풍 환기"
        status = "결로 발생! 창문 표면에 물방울이 맺힙니다."
        reason = f"창문 표면온도({tw:.1f}°C)가 이슬점({td:.1f}°C) 이하로 떨어졌습니다."
    elif diff <= 2.0:
        level = "주의"
        action = "쉬는 시간에 가벼운 환기 권장"
        status = "결로 주의! 표면온도가 이슬점에 근접했습니다."
        reason = f"창문 표면온도와 이슬점 차이가 {diff:.1f}°C로 좁아져 결로 위험이 있습니다."
    else:
        level = "안전"
        action = "쾌적한 상태 유지"
        status = "정상 상태 유지 중"
        reason = f"창문 표면온도가 이슬점보다 {diff:.1f}°C 높아 물방울이 맺히지 않습니다."

    return level, action, status, reason, diff


# 윈도우 비프음 출력
def play_alarm_sound(level):
    if not HAS_WINSOUND:
        return

    try:
        if level == "위험":
            for _ in range(3):
                winsound.Beep(1200, 250)
                time.sleep(0.1)
        elif level == "주의":
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        else:
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except Exception:
        pass


# 실내 온도, 습도, 창호 선택 입력받기
def get_indoor_conditions():
    print("\n[교실 실내 환경 입력] (엔터 누르면 기본값 적용)")

    # 실내 온도
    while True:
        raw = input(">> 교실 실내 온도(°C) [기본값: 20.0]: ").strip()
        if not raw:
            t_in = 20.0
            break
        try:
            t_in = float(raw)
            break
        except ValueError:
            print("숫자로 입력해주세요. (예: 21.5)")

    # 실내 습도
    while True:
        raw = input(">> 교실 실내 습도(%) [기본값: 50.0]: ").strip()
        if not raw:
            rh_in = 50.0
            break
        try:
            rh_in = float(raw)
            if 0.0 <= rh_in <= 100.0:
                break
            print("습도는 0에서 100 사이로 입력해주세요.")
        except ValueError:
            print("숫자로 입력해주세요. (예: 50)")

    # 창문 종류 선택
    print("\n창문 종류를 선택하세요:")
    for num, info in WINDOW_TYPES.items():
        print(f"  [{num}] {info['name']} (계수={info['factor']}, {info['desc']})")

    while True:
        raw = input(">> 번호 선택 (1~3) [기본값: 2]: ").strip()
        if not raw:
            choice = 2
            break
        if raw in ["1", "2", "3"]:
            choice = int(raw)
            break
        print("1, 2, 3 중에서 선택해주세요.")

    return t_in, rh_in, WINDOW_TYPES[choice]


# 최종 결과 리포트 출력
def print_report(t_in, rh_in, win_info, t_out, rh_out, source, loc_name, td, tw, level, action, status, reason, diff):
    print("\n" + "=" * 48)
    print("        교실 창문 결로 위험도 분석 리포트")
    print("=" * 48)

    print("[측정 환경]")
    print(f"  * 위치 정보 : {loc_name}")
    print(f"  * 실외 날씨 : 기온 {t_out:.1f}°C / 상대습도 {rh_out:.1f}% ({source})")
    print(f"  * 실내 환경 : 기온 {t_in:.1f}°C / 상대습도 {rh_in:.1f}%")
    print(f"  * 창호 종류 : {win_info['name']} (전달계수 {win_info['factor']}, {win_info['desc']})")
    print("-" * 48)

    print("[계산 결과]")
    print(f"  * 실내 이슬점 (Td)    : {td:.1f}°C")
    print(f"    └ 이유: 현재 실내 습도({rh_in:.1f}%)에서 공기 중 수증기가 물방울로 맺히는 온도")
    print(f"  * 창문 표면온도 (Tw) : {tw:.1f}°C")
    print(f"    └ 이유: 바깥 찬 기온 때문에 창문 표면이 실내보다 {t_in - tw:.1f}°C 낮아짐")
    print(f"  * 온도 차이 (Tw - Td) : {diff:+.1f}°C")
    print(f"  * 결로 판정 결과     : [{level}] {status}")
    print(f"    └ 판정 근거: {reason}")
    print("-" * 48)

    print("[환기 안내]")
    print(f"  >> 행동 요령: {action}")
    if level == "위험":
        print("  * 환기 효과 : 창문을 열어 습한 공기를 빼주면 이슬점이 내려가 결로가 사라집니다.")
    elif level == "주의":
        print("  * 환기 효과 : 미리 가볍게 환기하면 결로 발생을 사전에 예방할 수 있습니다.")
    else:
        print("  * 환기 효과 : 현재 적정 온습도가 잘 유지되고 있습니다.")
    print("=" * 48)

    play_alarm_sound(level)


def main():
    print("=" * 48)
    print("  교실 창문 결로 예측 및 환기 알림 프로그램")
    print("=" * 48)

    while True:
        # 위치 좌표 가져오기
        nx, ny, loc_name = get_location_coordinates()

        # 바깥 날씨 데이터 수집
        t_out, rh_out, source = get_outdoor_weather(nx, ny, loc_name)

        # 실내 온습도 및 창문 선택
        t_in, rh_in, win_info = get_indoor_conditions()

        # 이슬점, 표면온도 계산 및 위험도 판정
        td = calculate_dew_point(t_in, rh_in)
        tw = calculate_window_temp(t_in, t_out, win_info["factor"])
        level, action, status, reason, diff = evaluate_condensation(tw, td)

        # 결과 리포트 출력
        print_report(
            t_in, rh_in, win_info,
            t_out, rh_out, source, loc_name,
            td, tw,
            level, action, status, reason, diff
        )

        # 다시 측정할지 종료할지 선택
        while True:
            print("\n[메뉴]")
            print("  [1] 프로그램 종료")
            print("  [2] 조건 다시 입력하기 (재측정)")
            choice = input(">> 선택하세요 (1 또는 2) [기본값: 1]: ").strip()

            if choice in ["1", ""]:
                print("\n프로그램을 종료합니다. 쾌적한 교실 환경 유지하세요!\n")
                return
            elif choice == "2":
                print("\n" + "=" * 48)
                print(">> 새로운 조건으로 다시 측정을 시작합니다.")
                print("=" * 48)
                break
            else:
                print("1 또는 2를 입력해주세요.")


if __name__ == "__main__":
    main()
