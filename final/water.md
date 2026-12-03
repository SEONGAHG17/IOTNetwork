# 수위 센서 제어 웹 애플리케이션 코드 상세 해설

## 1. Python Flask 백엔드 코드 (`1118_flask.py`)

from flask import Flask, render_template, redirect, url_for, jsonify  # Flask 웹 프레임워크 및 HTML 렌더링·리다이렉트·JSON 응답 기능 임포트 (원본의 'From' 오타 수정 반영)
import spidev  # 라즈베리파이에서 SPI 통신을 제어하기 위한 spidev 라이브러리 임포트
from time import sleep  # 측정 주기 대기를 위한 sleep 함수 임포트

val_water = {"water_val" : "0"}  # 수위 센서 전압 값을 문자열로 보관할 딕셔너리 생성 (초기값 "0")
app = Flask(__name__)  # 현재 모듈을 기준으로 Flask 웹 애플리케이션 객체 생성

spi = spidev.SpiDev()  # SPI 통신을 제어할 SpiDev 인스턴스 생성
spi.open(0,0)  # SPI 버스 0번, 칩 선택(CE) 0번 포트 오픈
spi.max_speed_hz = 1000000  # SPI 통신 클럭 속도를 1,000,000Hz(1MHz)로 설정
spi.mode = 3  # SPI 통신 모드(클럭 극성 및 위상 조합)를 3으로 설정
WATER_CHANNEL = 0  # 수위 센서가 연결된 MCP3008 ADC 입력 채널 번호를 0번(CH0)으로 지정

def readAnalog(channel):  # 지정한 ADC 채널의 아날로그-디지털 변환 값을 읽어오는 함수 정의
    r = spi.xfer2([1, (8 + channel) << 4, 0])  # 시작 비트(1)와 채널 선택 비트를 담은 3바이트 송수신 후 응답 리스트 r 저장
    adc_out = ((r[1]&3) << 8) + r[2]  # 응답의 하위 10비트((r[1]의 하위 2비트 << 8) + r[2])를 조합해 0~1023 정수 생성
    return adc_out  # 변환된 10비트 디지털 값 반환

def main():  # 수위 센서의 전압을 반복 측정해 전역 상태에 기록하는 함수 정의
    while True:  # 측정 루프를 무한 반복
        voltage = readAnalog(WATER_CHANNEL) * 3.3/1024  # 0~1023 디지털 값을 3.3V 기준 전압 비율로 환산
        val_water["water_val"] = str(voltage)  # 계산된 전압 값을 문자열로 변환해 val_water 딕셔너리에 저장
        print(voltage)  # 터미널 콘솔에 현재 측정된 전압 출력
        sleep(1)  # 1초 동안 대기 후 다음 측정 수행
    return redirect(url_for("home"))  # 루프 종료 시 홈 경로('/')로 이동 (while True로 인해 실제 도달하지 않음)


@app.route("/water")  # '/water' URL 경로로 들어오는 요청을 아래 함수와 연결
def get_water():  # 현재 저장된 수위 전압 값을 JSON으로 응답하는 뷰 함수 정의
    return jsonify({"water" : val_water["water_val"]})  # {"water": 값} 형태의 JSON 데이터 반환


@app.route("/")  # 기본 루트 경로('/') 요청을 아래 함수와 연결
def home():  # 메인 웹 페이지를 렌더링하는 뷰 함수 정의
    return render_template("index.html")  # templates/index.html 파일을 읽어 브라우저에 응답

@app.route("/on")  # '/on' URL 경로 요청을 아래 함수와 연결
def water_on():  # 측정 시작 버튼 클릭 시 호출되는 라우트 핸들러 정의
    main()  # 수위 측정 루프 함수 main() 실행
    return redirect(url_for("home"))  # 실행 종료 후 홈 경로('/')로 리다이렉트

@app.route("/off")  # '/off' URL 경로 요청을 아래 함수와 연결
def water_off():  # 측정 중지/초기화 버튼 클릭 시 호출되는 라우트 핸들러 정의
    val_water["water_val"] = "0"  # 저장된 수위 전압 값을 초기값 "0"으로 되돌림
    return redirect(url_for("home"))  # 초기화 후 홈 경로('/')로 리다이렉트


if __name__ == "__main__":  # 이 파일을 직접 실행했을 때만 아래 서버 구동 코드 실행
    app.run(host="192.168.1.116", port=8000)  # 지정한 호스트 IP(192.168.1.116)와 포트(8000)로 Flask 서버 시작[span_0](start_span)[span_0](end_span)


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
