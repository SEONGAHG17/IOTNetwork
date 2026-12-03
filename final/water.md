# 수위 센서 제어 웹 애플리케이션 코드 상세 해설

## 1. Python Flask 백엔드 코드 (`1118_flask.py`)

MCP3008(ADC 칩)과 SPI 통신을 수행하여 수위 센서의 아날로그 출력 전압을 1초마다 측정하고, 웹 브라우저에 JSON 형태로 제공하는 서버 코드입니다.

### 1-1. 라이브러리 임포트 및 전역 변수 설정

* `From flask import Flask, render_template, redirect, url_for, jsonify`: 웹 서버 구동(`Flask`), HTML 렌더링(`render_template`), 경로 이동(`redirect`, `url_for`), JSON 응답 반환(`jsonify`) 모듈을 불러옵니다. *(주의: 실제 실행 시 파이썬 문법에 맞게 대문자 `From`을 소문자 `from`으로 수정해야 합니다.)*
* `import spidev`: 라즈베리파이의 하드웨어 SPI 인터페이스를 제어하기 위한 라이브러리를 불러옵니다.
* `from time import sleep`: 측정 주기를 제어하기 위해 지연 함수(`sleep`)를 불러옵니다.
* `val_water = {"water_val" : "0"}`: 측정된 수위 전압 값을 문자열 형태로 저장하는 전역 딕셔너리이며 초기값은 `"0"`입니다.
* `app = Flask(__name__)`: 현재 실행 모듈을 기준으로 Flask 애플리케이션 인스턴스를 생성합니다.

### 1-2. SPI 통신 초기화 및 ADC 아날로그 값 읽기

* `spi = spidev.SpiDev()`: SPI 장치 제어를 위한 `SpiDev` 객체를 생성합니다.
* `spi.open(0,0)`: SPI 버스 `0`번, 칩 선택(CE) `0`번 포트를 활성화합니다.
* `spi.max_speed_hz = 1000000`: SPI 클럭 전송 속도를 `1,000,000Hz` (`1MHz`)로 설정합니다.
* `spi.mode = 3`: 클럭 극성(CPOL)과 위상(CPHA) 설정인 SPI 모드 `3`을 지정합니다.
* `WATER_CHANNEL = 0`: 수위 센서가 연결된 MCP3008의 입력 채널 번호를 `0`번(`CH0`)으로 지정합니다.
* `def readAnalog(channel):`: 지정된 ADC 채널에서 디지털 변환 값을 읽어오는 함수를 정의합니다.
* `r = spi.xfer2([1, (8 + channel) << 4, 0])`: 시작 비트(`1`)와 싱글-엔디드 모드 및 채널 선택 비트를 포함한 3바이트를 전송하고, 동시에 MCP3008로부터 3바이트 응답을 받아 리스트 `r`에 저장합니다.
* `adc_out = ((r[1]&3) << 8) + r[2]`: 응답 바이트 중 두 번째 바이트의 하위 2비트(`r[1] & 3`)를 상위 비트로 8칸 이동시키고 세 번째 바이트(`r[2]`)를 더해 `0 ~ 1023` 범위의 10비트 정수를 조합합니다.
* `return adc_out`: 변환된 10비트 정수 값을 반환합니다.

### 1-3. 수위 측정 루프 및 Flask 라우팅

* `def main():`: 수위 센서의 전압을 주기적으로 측정하여 전역 상태에 기록하는 메인 루프 함수입니다.
* `while True:`: 측정이 시작되면 수위 값을 계속 갱신하도록 무한 반복합니다.
* `voltage = readAnalog(WATER_CHANNEL) * 3.3/1024`: `0 ~ 1023` 단계의 디지털 값을 기준 전압 `3.3V` 비율(`3.3 / 1024`)로 환산해 실제 전압 값을 계산합니다.
* `val_water["water_val"] = str(voltage)`: 계산된 전압 실수값을 문자열로 변환해 전역 딕셔너리 `val_water`에 갱신합니다.
* `print(voltage)`: 서버 터미널 콘솔에 현재 측정된 전압 값을 출력합니다.
* `sleep(1)`: 다음 측정까지 `1초`간 대기합니다.
* `return redirect(url_for("home"))`: 루프 종료 시 홈 화면으로 이동하도록 작성된 반환문입니다. *(앞선 `while True` 무한 루프로 인해 실제로는 도달하지 않습니다.)*
* `@app.route("/water")`: 클라이언트가 `/water` 경로로 GET 요청을 보낼 때 아래 함수를 연결합니다.
* `def get_water():`: 현재 저장된 수위 값을 반환하는 API 핸들러 함수입니다.
* `return jsonify({"water" : val_water["water_val"]})`: 현재 수위 전압 값을 `{"water": "..."}` 형식의 JSON 데이터로 응답합니다.
* `@app.route("/")`: 루트 경로(`/`) 접속 시 실행할 함수를 지정합니다.
* `def home():`: 기본 웹 페이지를 반환하는 뷰 함수입니다.
* `return render_template("index.html")`: `templates/index.html` 파일을 렌더링하여 브라우저에 전송합니다.
* `@app.route("/on")`: `/on` 경로 요청을 처리하는 라우트입니다.
* `def water_on():`: 측정 시작 버튼 클릭 시 호출되는 함수입니다.
* `main()`: 수위 측정 루프(`main()`)를 실행합니다.
* `return redirect(url_for("home"))`: 처리 후 메인 화면(`/`)으로 리다이렉트합니다.
* `@app.route("/off")`: `/off` 경로 요청을 처리하는 라우트입니다.
* `def water_off():`: 측정 중지/초기화 버튼 클릭 시 호출되는 함수입니다.
* `val_water["water_val"] = "0"`: 저장된 수위 전압 문자열을 `"0"`으로 초기화합니다.
* `return redirect(url_for("home"))`: 초기화 후 메인 화면(`/`)으로 리다이렉트합니다.

### 1-4. 웹 서버 실행 진입점

* `if __name__ == "__main__":`: 해당 스크립트가 메인 프로그램으로 직접 실행될 때만 내부 코드를 실행합니다.
* `app.run(host="192.168.1.116", port=8000)`: 지정한 IP 주소(`192.168.1.116`)와 포트(`8000`)에서 Flask 웹 서버를 구동합니다.

---

## 2. HTML 프론트엔드 코드 (`index.html`) — 라인별 주석 해설

사용자에게 측정 시작/중지 제어 버튼을 제공하고, 백그라운드에서 1초마다 `/water` API를 비동기 호출하여 수위 전압 수치와 텍스트 색상을 실시간으로 갱신하는 웹 페이지입니다.

```html
<!DOCTYPE html> <!-- 현재 문서가 HTML5 표준 문서임을 브라우저에 선언 -->
<html lang="en"> <!-- HTML 문서의 최상위 루트 요소 시작 (기본 언어: 영어) -->
<head> <!-- 문서의 메타데이터, 제목, 스타일, 스크립트를 담는 영역 시작 -->
    <meta charset="UTF-8"> <!-- 한글 및 특수문자가 깨지지 않도록 UTF-8 문자 인코딩 설정 -->
    <meta name="viewport" content="width=device-width, initial-scale=1.0"> <!-- 모바일 및 PC 화면 너비에 맞춰 배율을 1.0으로 초기화 -->
    <title>WATER</title> <!-- 웹 브라우저 탭에 표시될 페이지 제목 지정 -->

        <script> <!-- 클라이언트 측 동적 제어를 위한 자바스크립트 코드 블록 시작 -->
        function updateState(){ // 서버로부터 최신 수위 센서 값을 비동기로 가져와 화면을 갱신하는 함수 정의
            fetch('/water') // Flask 서버의 '/water' 라우트로 HTTP GET 요청 전송
            .then(Response => Response.json()) // 서버가 보낸 응답 본문을 JSON 객체로 파싱
            .then(data => { // 파싱된 JSON 데이터(data)를 받아 화면 요소를 업데이트하는 콜백 시작
                if(data.water != '0'){ // 측정된 수위 값(data.water)이 초기값 '0'이 아닌 경우 (측정 중/수위 감지 상태)
                    document.getElementById("val").style.color = "red" // id가 "val"인 요소의 글자 색상을 빨간색으로 변경
                }else{ // 측정된 수위 값이 '0'인 경우 (대기 또는 초기화 상태)
                    document.getElementById("val").style.color = "blue" // id가 "val"인 요소의 글자 색상을 파란색으로 변경
                } // 조건문 종료
                    document.getElementById("val").innerHTML=data.water // id가 "val"인 요소 내부 텍스트를 서버에서 받은 수위 값으로 교체
                } // 두 번째 then 콜백 함수 종료
            ) // fetch 프로미스 체이닝 종료
        } // updateState 함수 정의 종료

        window.onload = function(){ // 웹 페이지의 모든 HTML 요소가 로드된 직후 실행할 이벤트 핸들러 등록
            updateState() // 페이지가 열리자마자 기다리지 않고 즉시 1회 상태 조회 실행
            setInterval(updateState, 1000) // 이후 1000ms(1초) 간격으로 updateState 함수를 주기적으로 반복 호출
        } // window.onload 이벤트 핸들러 종료
    </script> <!-- 자바스크립트 코드 블록 종료 -->

    <style> <!-- 페이지 내부 요소들의 디자인을 정의하는 CSS 스타일 블록 시작 -->
        body{ // 문서 본문(body) 전체에 적용할 스타일 규칙 시작
            font-family: Arial, Helvetica, sans-serif; // 기본 글꼴을 산세리프 계열 폰트로 지정
            text-align: center; margin-top: 100px; // 내부 텍스트와 인라인 요소를 가운데 정렬하고 상단 여백을 100px 부여
        } // body 스타일 규칙 종료
        button{ // 모든 버튼(<button>) 태그에 공통으로 적용할 스타일 규칙 시작
            font-size: 24px; // 버튼 내부 글자 크기를 24px로 크게 설정
            padding: 15px 30px; // 버튼 안쪽 여백을 상하 15px, 좌우 30px로 설정
            margin: 20px; // 버튼 바깥쪽 여백을 사방 20px로 설정하여 버튼 간 간격 확보
            border: none; // 기본 브라우저 버튼 테두리 선 제거
            cursor: pointer; // 마우스 커서를 올렸을 때 클릭 가능한 손가락 모양으로 표시
            border-color: bisque; // 테두리 색상을 bisque로 지정 (위 border: none 설정으로 실제 선은 보이지 않음)
        } // button 스타일 규칙 종료

    </style> <!-- CSS 스타일 블록 종료 -->
</head> <!-- 문서 메타데이터 영역 종료 -->
<body> <!-- 실제 웹 브라우저 화면에 렌더링되는 본문 영역 시작 -->

    <h1>RPI  : Measure Water</h1> <!-- 페이지 최상단 대제목 출력 -->

    <a href="/on"> <!-- 클릭 시 서버의 '/on' 경로로 GET 요청을 보내는 하이퍼링크 시작 -->
        <button> Start Measure Water </button> <!-- 수위 측정 시작 버튼 표시 -->
    </a> <!-- '/on' 링크 종료 -->
    <a href="/off"> <!-- 클릭 시 서버의 '/off' 경로로 GET 요청을 보내는 하이퍼링크 시작 -->
        <button> Stop Measure Water </button> <!-- 수위 측정 중지 및 초기화 버튼 표시 -->
    </a> <!-- '/off' 링크 종료 -->
    <p>distance : <b id="val">0</b></p> <!-- 현재 측정 수치를 표시하는 문단 (id="val" 영역이 JS에 의해 1초마다 갱신됨) -->
</body> <!-- 본문 영역 종료 -->
</html> <!-- HTML 문서 종료 -->
