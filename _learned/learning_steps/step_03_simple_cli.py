from step_02_set_get_functions import get_value, set_value  # 앞 단계에서 만든 SET과 GET 함수를 가져온다.


while True:  # 사용자가 quit을 입력할 때까지 계속 반복한다.
    line = input("easy-redis> ").strip()  # 입력창을 보여주고 앞뒤 공백을 제거한다.
    if line.lower() == "quit":  # 입력한 글자가 quit인지 확인한다.
        break  # quit이면 반복을 끝내고 프로그램을 종료한다.
    if line == "":  # 아무 글자도 입력하지 않았는지 확인한다.
        continue  # 빈 입력이면 처음으로 돌아가 다시 입력받는다.

    parts = line.split()  # 입력을 공백 기준으로 나눈다.
    command = parts[0].upper()  # 첫 번째 단어를 대문자 명령어로 바꾼다.

    if command == "SET" and len(parts) == 3:  # SET, Key, Value 세 부분인지 확인한다.
        print(set_value(parts[1], parts[2]))  # Key와 Value를 저장하고 결과를 출력한다.
    elif command == "GET" and len(parts) == 2:  # GET, Key 두 부분인지 확인한다.
        print(get_value(parts[1]))  # Key로 Value를 찾아 결과를 출력한다.
    else:  # SET이나 GET의 올바른 모양이 아니면 잘못된 입력이다.
        print("사용법: SET key value 또는 GET key 또는 quit")  # 사용할 수 있는 명령어 모양을 알려준다.
