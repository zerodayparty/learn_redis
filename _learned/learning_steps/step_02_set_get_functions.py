keys = []  # 여러 Key를 순서대로 담을 빈 목록을 만든다.
values = []  # 여러 Value를 Key와 같은 순서로 담을 빈 목록을 만든다.


def find_index(key):  # Key가 몇 번째 칸에 있는지 찾는 함수를 만든다.
    index = 0  # 첫 번째 칸인 0번부터 확인한다.
    while index < len(keys):  # 모든 Key를 확인할 때까지 반복한다.
        if keys[index] == key:  # 현재 칸의 Key가 찾는 Key와 같은지 확인한다.
            return index  # 같은 Key를 찾으면 그 칸 번호를 반환한다.
        index = index + 1  # 다음 칸으로 이동한다.
    return -1  # 끝까지 못 찾으면 없다는 뜻으로 -1을 반환한다.


def set_value(key, value):  # Key와 Value를 저장하는 SET 함수를 만든다.
    index = find_index(key)  # 같은 Key가 이미 저장되어 있는지 찾는다.
    if index == -1:  # 같은 Key가 없으면 새로 추가해야 한다.
        keys.append(key)  # Key 목록 맨 뒤에 새 Key를 추가한다.
        values.append(value)  # 같은 위치의 Value 목록에 새 Value를 추가한다.
    else:  # 같은 Key가 이미 있으면 기존 값을 바꿔야 한다.
        values[index] = value  # 찾은 칸의 Value를 새 Value로 바꾼다.
    return "OK"  # 저장에 성공했다는 뜻으로 OK를 반환한다.


def get_value(key):  # Key로 Value를 찾는 GET 함수를 만든다.
    index = find_index(key)  # 찾는 Key가 몇 번째 칸에 있는지 확인한다.
    if index == -1:  # Key를 찾지 못했는지 확인한다.
        return "(nil)"  # Key가 없으면 nil을 반환한다.
    return values[index]  # Key가 있으면 같은 칸의 Value를 반환한다.


if __name__ == "__main__":  # 이 파일을 직접 실행했을 때만 아래 실습을 실행한다.
    print(set_value("name", "Alice"))  # name Key에 Alice를 저장하고 OK를 출력한다.
    print(get_value("name"))  # name Key를 조회하고 Alice를 출력한다.
    print(get_value("age"))  # 없는 age Key를 조회하고 nil을 출력한다.
