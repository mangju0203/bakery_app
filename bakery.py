import sqlite3
import pandas as pd
#requesrs 는 인터넷 너머 서비스에 요청을 보내는 도구
import requests
import folium 

df = pd.read_csv("bakery_list.csv")
# sqlite3 는 파이썬에서 SQLite 데이터베이스를 사용할 수 있게 해주는 기본 라이브러리
# bakery_map.db 라는 SQLite 데이터베이스 파일에 연결하는 부분(없으면 생성)
connection = sqlite3.connect("bakery_map.db")
# 판다스 데이터프레임 df를 SQLite 데이터베이스에 테이블 형태로 저장
df.to_sql("bakeries", connection, if_exists="replace", index=False)

# 첫 쿼리
query = """
SELECT 이름, 지역, 리뷰수
FROM bakeries
ORDER BY 리뷰수 DESC
"""

result = pd.read_sql(query, connection)
print(result)

# 지역별 비교
query2= """
SELECT 지역, COUNT(*) as 빵집수, CAST(AVG(리뷰수) AS INTEGER) as 평균리뷰수
FROM bakeries
GROUP BY 지역
ORDER BY 평균리뷰수 DESC
""" 

result2 = pd.read_sql(query2, connection)
print(result2)

import os
from dotenv import load_dotenv

# .env 파일에 적힌 값들을 읽어와서 파이썬이 쓸 수 있게 불러옴
load_dotenv()

# 방금 불러온 값들 중에서 "KAKAO_API_KEY"라는 이름의 값을 꺼내옴
KAKAO_API_KEY = os.getenv("KAKAO_API_KEY")


def get_coordinates(place_name):
    """빵집 이름 넣으면 위도/경도를 돌려주는 함수""" # 독스트링 : 함수기 어떤 기능을 하는지 설명하는 문장

    # 카카오 장소 검색 api 주소
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    # 헤더에 API 키를 넣어서 나 인증된 사람이라고 알림
    # 카카오 API를 사용하려면 요청을 보내는 사람이 정상적으로 API키를 발급받은 사용자인지 인증해야햄
    # url: 카카오 장소 검색할 때 사용하는 창구의 주소
    # place_name: 창구에 전달할 검색어
    # API키: 요청할 권한이 있다는 것을 보여주는 신분증

    # 카카오 API를 사용하려면 발급받은 REST API 키를 요청에 넣어야됨 
    # API키는 GitHub에 그대로 올리면 안됨 
    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}

    # 카카오 API에 전달할 검색 조건을 딕셔너리로 만듭니다
    params = {
        "query": place_name
    }

    #request는 파이썬에서 인터넷 서버와 통신할 때 사용하는 라이브러리
    # requests.get()은 GET 방식으로 요청을 보내는 함수
    #requests.get()는 카카오 서버에 "API키로 저를 인증해주시고, 성심당 본점을 검색해서 결과를 보내주세요"라고 요청하는 것
    #카카오 서버가 보낸 응답 결과는 response 변수에 저장
    response = requests.get(
        url, # 요청을 보낼 카카오 api 주소
        headers = headers, # REST API 키가 들어있는 인증 정보
        params = params # 검색할 장소 이름이 들어 있는 검색 조건 
    )

    # response에는 카ㅏㅋ오 서버가 보내준 전체 응답이 들어있음
    # 그 중 JSON 형식으로 전달된 검색 결과를 파이썬에서 사용하기 쉬운 형태로 변환하는 것이 .json()
    # 반환된 결과를 data 변수에 저장
    data = response.json()



    # data 딕셔너리의 documents에는 검색된 장소 목록이 들어 있음
    # 검색 결과가 있으면 안에 장소 정보(True가 있고 없으면 빈 리스트(False)
    if data['documents']:
        # 카카오 API에서는 y가 위도 
        y = data['documents'][0]["y"]
        x = data['documents'][0]["x"]
        # 찾은 위도와 결고를 호출한 위치로 돌려줌
        return y, x
    else:
        return None, None
# ger_coordinates 함수를 호출하여 "성심당 본전 대전 " 이라는 장소를 검색 
lat, lng = get_coordinates("성심당 본점")
print(f"위도:{lat}, 경도:{lng}")


# 성심당 좌표를 중심으로 지도 생성
bakery_map = folium.Map(
    location = [lat,lng], # 지도 중심 좌표: 위도, 경도
    zoom_start = 17
)

folium.Marker(
    location=[lat,lng],
    popup = '성심당 본점',
    tooltip = "성심당 본점"
).add_to(bakery_map)

bakery_map.save("bakery_map.html")
print("bakery_map.html 파일이 생성되었습니다")