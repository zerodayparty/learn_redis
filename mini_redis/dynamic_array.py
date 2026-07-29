class DynamicArray:  # 직접 만든 동적 배열 클래스다.
    def __init__(self, capacity=4):  # 처음 배열 크기를 정해서 준비한다.
        if capacity < 1:  # 배열 크기가 1보다 작으면 쓸 수 없다.
            capacity = 1  # 최소 크기를 1로 맞춘다.
        self._capacity = capacity  # 현재 담을 수 있는 최대 칸 수를 저장한다.
        self._size = 0  # 실제로 들어 있는 데이터 개수를 0으로 시작한다.
        self._items = [None] * self._capacity  # 비어 있는 칸을 capacity만큼 만든다.

    def size(self):  # 실제 데이터 개수를 알려준다.
        return self._size  # 현재 들어 있는 개수를 반환한다.

    def capacity(self):  # 현재 배열 용량을 알려준다.
        return self._capacity  # 현재 준비된 칸 수를 반환한다.

    def append(self, value):  # 배열 맨 뒤에 값을 추가한다.
        if self._size >= self._capacity:        # 빈 칸이 없으면 배열을 키워야 한다.
            self._resize(self._capacity * 2)    # 용량을 2배로 늘린다.
        self._items[self._size] = value         # 맨 뒤 빈 칸에 값을 넣는다.
        self._size = self._size + 1             # 실제 데이터 개수를 1 늘린다.

    def get(self, index):                   # 원하는 위치의 값을 꺼낸다.
        self._check_index(index)            # 위치가 올바른지 먼저 확인한다.
        return self._items[index]           # 해당 위치의 값을 반환한다.

    def set(self, index, value):            # 원하는 위치의 값을 바꾼다.
        self._check_index(index)            # 위치가 올바른지 먼저 확인한다.
        self._items[index] = value      # 해당 위치에 새 값을 넣는다.

    def remove_at(self, index):  # 원하는 위치의 값을 삭제한다.
        self._check_index(index)  # 위치가 올바른지 먼저 확인한다.
        removed = self._items[index]  # 삭제할 값을 잠깐 저장한다.
        current = index  # 한 칸씩 당기기 시작할 위치를 저장한다.
        while current < self._size - 1:  # 마지막 데이터 전까지 반복한다.
            self._items[current] = self._items[current + 1]  # 오른쪽 값을 왼쪽으로 당긴다.
            current = current + 1  # 다음 위치로 이동한다.
        self._items[self._size - 1] = None  # 마지막에 남은 중복 값을 비운다.
        self._size = self._size - 1  # 실제 데이터 개수를 1 줄인다.
        return removed  # 삭제했던 값을 반환한다.

    def _resize(self, new_capacity):  # 내부 배열 크기를 새 크기로 바꾼다.
        new_items = [None] * new_capacity  # 새 크기의 빈 배열을 만든다.
        index = 0  # 복사를 시작할 위치를 0으로 둔다.
        while index < self._size:  # 실제 데이터 개수만큼 반복한다.
            new_items[index] = self._items[index]  # 기존 값을 새 배열에 복사한다.
            index = index + 1  # 다음 위치로 이동한다.
        self._items = new_items  # 내부 배열을 새 배열로 교체한다.
        self._capacity = new_capacity  # 현재 용량 값을 새 크기로 바꾼다.

    def _check_index(self, index):  # 인덱스가 안전한 범위인지 확인한다.
        if index < 0 or index >= self._size:  # 0보다 작거나 데이터 개수 이상이면 잘못된 위치다.
            raise IndexError("array index out of range")  # 잘못된 위치라는 에러를 낸다.
