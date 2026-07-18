saved_key = "name"  # 저장할 Key를 name으로 정한다.
saved_value = "Alice"  # name Key에 연결할 Value를 Alice로 정한다.
search_key = "name"  # 찾고 싶은 Key를 name으로 정한다.

if search_key == saved_key:  # 찾는 Key와 저장된 Key가 같은지 확인한다.
    print(saved_value)  # Key가 같으면 저장된 Value를 출력한다.
else:  # 찾는 Key와 저장된 Key가 다르면 값이 없는 경우다.
    print("(nil)")  # 값이 없다는 뜻으로 nil을 출력한다.
