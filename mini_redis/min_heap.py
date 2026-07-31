
# MinHeap (최소 힙) - TTL 만료 관리를 위한 자료구조
#
# 힙이란?
#   - 부모가 항상 자식보다 작거나 같은 규칙을 가진 "완전 이진 트리"다.
#   - 배열(list)로 표현하면: 인덱스 i의 부모는 (i-1)//2, 왼쪽 자식은 2*i+1, 오른쪽 자식은 2*i+2
#   - 루트(index=0)에 항상 가장 작은 값이 있다 → 가장 빨리 만료될 키를 O(1)로 확인 가능
#
# 저장 형태: (expire_at, key)  ← 파이썬 튜플(tuple)로 저장
#   - expire_at: 만료될 시각 (time.time() 기준 숫자)
#   - key: 어떤 키가 만료될지


class MinHeap:  # 가장 작은 값이 맨 위에 오는 최소 힙 클래스다.
    def __init__(self):  # 빈 힙을 만든다.
        self._items = []  # 힙 내부 저장소로 파이썬 기본 list를 사용한다.
                          # list는 dict/set이 아니므로 제약사항에 해당하지 않는다.

    def size(self):  # 힙에 들어 있는 개수를 알려준다.
        return len(self._items)  # list 길이가 곧 힙 크기다.


    def push(self, expire_at, key):  # 새 만료 정보를 힙에 넣는다.

        self._items.append((expire_at, key))  # (만료시각, 키) 튜플을 맨 뒤에 추가한다.

        self._heapify_up(len(self._items) - 1)  # 방금 추가한 마지막 위치부터 위로 올리며 정렬한다.


    def peek(self):  # 가장 빠른 만료 정보를 삭제하지 않고 본다.
        if len(self._items) == 0:  # 힙이 비어 있으면 볼 것이 없다.
            return None  # 빈 힙이라는 뜻으로 None을 반환한다.
        return self._items[0]  # 인덱스 0이 항상 가장 작은 값(가장 빨리 만료되는 키)이다.

    def pop(self):  # 가장 빠른 만료 정보를 꺼내서 삭제한다.
        if len(self._items) == 0:  # 힙이 비어 있으면 꺼낼 것이 없다.
            return None  # 빈 힙이라는 뜻으로 None을 반환한다.
        
        root = self._items[0]  # 맨 위(가장 빨리 만료되는) 아이템을 잠깐 저장한다.

        last = self._items.pop()  # 맨 뒤 아이템을 list에서 꺼낸다. (list.pop()은 '삭제'와 '반환'을 동시에 수행한다.)
        
        if len(self._items) > 0:  # 뒤 아이템을 꺼낸 뒤에도 남은 아이템이 있으면 정리가 필요하다.
            self._items[0] = last  # 맨 뒤 아이템을 루트 자리(0번)로 옮긴다.
            self._heapify_down(0)  # 루트부터 아래로 내려가며 힙 규칙을 다시 맞춘다.
        
        return root  # 원래 가장 작았던 (expire_at, key) 튜플을 반환한다.


    # 🔥 보통 만료 시간을 추가한 경우, 최소힙 자리를 찾아가기 위해 실행 
    def _heapify_up(self, index):  # 아래에서 위로 올라가며 힙 규칙을 맞춘다.
        # 새로 추가된 요소가 부모보다 작으면 위로 올려야 한다.
        
        current = index  # 현재 검사할 위치를 저장한다.
        
        while current > 0:  # 루트(0번)에 도착할 때까지 반복한다.
            
            parent = (current - 1) // 2  # 부모 위치 공식: (자식 인덱스 - 1) // 2
            
            if self._items[current] < self._items[parent]:  # 현재 값이 부모보다 작으면 바꿔야 한다.
            
                # 튜플 비교: (expire_at1, key1) < (expire_at2, key2)
                # → expire_at이 작으면 더 먼저 만료된다 → 위로 올라가야 한다.
                self._swap(current, parent)  # 현재 위치와 부모 위치를 바꾼다.
            
                current = parent  # 올라간 위치에서 다시 검사한다.
            
            
            else:  # 현재 값이 부모보다 크거나 같으면 힙 규칙이 이미 맞다.
                break  # 더 올라가지 않고 끝낸다.


    # 🔥 보통 만료된 정보를 꺼내어 삭제할 떄, 루트 노드 삭제 후 맨 뒤에 있던 노드를 루트 노드로 가져오면서 실행
    def _heapify_down(self, index):  # 위에서 아래로 내려가며 힙 규칙을 맞춘다.
        # 루트로 올라온 요소가 자식보다 크면 아래로 내려야 한다.
        
        current = index  # 현재 검사할 위치를 저장한다.
        
        n = len(self._items)  # 힙 크기를 미리 저장한다.
        
        while True:  # 더 내려갈 수 없을 때까지 반복한다.
            left = current * 2 + 1  # 왼쪽 자식 위치 공식: 2 * 부모 인덱스 + 1

            
            right = current * 2 + 2  # 오른쪽 자식 위치 공식: 2 * 부모 인덱스 + 2
            
            smallest = current  # 일단 현재 위치가 가장 작다고 가정한다.
            
            if left < n and self._items[left] < self._items[smallest]:  # 왼쪽 자식이 있고 더 작으면 선택한다.
                smallest = left  # 가장 작은 위치를 왼쪽 자식으로 바꾼다.
            
            if right < n and self._items[right] < self._items[smallest]:  # 오른쪽 자식이 있고 더 작으면 선택한다.
                smallest = right  # 가장 작은 위치를 오른쪽 자식으로 바꾼다.
            
            if smallest == current:  # 현재 위치가 이미 가장 작으면 더 내려갈 필요 없다.
                break  # 힙 정리를 멈춘다.
            
            self._swap(current, smallest)  # 현재 위치와 가장 작은 자식 위치를 바꾼다.
            
            current = smallest  # 내려간 위치에서 다시 검사한다.





    def _swap(self, i, j):  # 리스트 안 두 위치의 값을 바꾼다.
        self._items[i], self._items[j] = self._items[j], self._items[i]  # 파이썬 다중 대입으로 한 번에 바꾼다.
