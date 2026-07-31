from mini_redis.doubly_linked_list import DoublyLinkedList  # 직접 만든 이중 연결 리스트를 가져온다.


class HashEntry:  # 해시맵 버킷 안에 저장할 key-value 한 쌍이다.
    def __init__(self, key, value):  # 키와 값을 받아서 엔트리를 만든다.
        self.key = key  # 데이터를 찾을 때 쓸 키를 저장한다.
        self.value = value  # 키에 연결된 실제 값을 저장한다.


class HashMap:  # dict 없이 직접 만든 해시맵 클래스다.
    def __init__(self, initial_capacity=8):  # 처음 버킷 개수를 정해서 해시맵을 만든다.
        if initial_capacity < 1:  # 버킷 개수가 1보다 작으면 사용할 수 없다.
            initial_capacity = 1  # 최소 버킷 개수를 1로 맞춘다.
        self._capacity = initial_capacity  # 현재 버킷 개수를 저장한다.
        self._size = 0  # 저장된 key-value 개수를 0으로 시작한다.
        self._buckets = self._create_buckets(self._capacity)  # 버킷 배열을 만든다.


    def size(self):  # 저장된 key-value 개수를 알려준다.
        return self._size  # 현재 저장 개수를 반환한다.


    def put(self, key, value):  # 키에 값을 저장하거나 기존 값을 바꾼다.
        node = self._find_node(key)  # 넣기 전에 이미 같은 키가 있는지 먼저 찾는다.

        if node is not None:  # 같은 키가 있으면 새로 추가하지 않고 값만 바꾼다.
            old_value = node.data.value  # 기존 값을 잠깐 저장한다.
            node.data.value = value  # 기존 엔트리의 값을 새 값으로 바꾼다.
            return old_value  # 바뀌기 전 값을 반환한다.

        # 🔥 로드 팩터가 0.75를 넘는지 확인하는 로직 (별도 함수분리가 가능해보인다.)
            # ⚠️ 로드 팩터: 버킷이 꽉 차는 것이 문제라기 보다는 충돌이 많아져 체이닝 DLL이 길어지는 것을 막기 위해 확장
        if (self._size + 1) / self._capacity > 0.75:  # 추가 후 로드 팩터가 0.75를 넘는지 본다.
            self._resize(self._capacity * 2)  # 버킷 개수를 2배로 늘린다.
        
        self._put_new_entry(key, value)  # 새 키와 값을 버킷에 넣는다.
        
        return None  # 기존 값이 없었다고 알려준다.


    def get(self, key):                 # 키로 값을 조회한다.
        node = self._find_node(key)     # 키가 들어 있는 노드를 찾는다.
        if node is None:                # 키가 없으면 값도 없다.
            return None                 # 찾지 못했다는 뜻으로 None을 반환한다.
        return node.data.value          # 찾은 엔트리의 값을 반환한다.



    def contains(self, key):  # 키가 존재하는지 확인한다.
        return self._find_node(key) is not None  # 노드를 찾으면 True, 못 찾으면 False다.



    def remove(self, key):                  # 키와 연결된 값을 삭제한다.
        bucket = self._bucket_for_key(key)  # 키가 들어갈 버킷을 찾는다.

        node = bucket.head                  # 버킷의 첫 노드부터 검사한다.
        
        while node is not None:             # 버킷 끝까지 반복한다.
            if node.data.key == key:        # 현재 노드의 키가 삭제할 키인지 확인한다.
                value = node.data.value     # 삭제 전에 값을 잠깐 저장한다.
                
                bucket.remove_node(node)    # 🔥 버킷 연결 리스트에서 노드를 삭제한다.
                
                self._size = self._size - 1  # 전체 저장 개수를 1 줄인다.
                
                return value  # 삭제한 값을 반환한다.
            node = node.next  # 다음 노드로 이동한다.
        
        return None  # 키를 찾지 못하면 None을 반환한다.



    def keys(self):         # 저장된 모든 키를 파이썬 list로 반환한다.
        result = []         # 키를 담을 빈 파이썬 list를 만든다. (파이썬 기본 list는 dict/set이 아니다)
        bucket_index = 0    # 첫 번째 버킷부터 확인한다.

        while bucket_index < self._capacity:      # 모든 버킷을 검사한다.
            bucket = self._buckets[bucket_index]  # Python list에서 현재 버킷을 꺼낸다.
            node = bucket.head                    # 현재 버킷의 첫 노드부터 본다.
            while node is not None:               # 버킷 연결 리스트를 끝까지 돈다.
                result.append(node.data.key)      # 현재 엔트리의 키를 list에 넣는다.
                node = node.next                  # 다음 노드로 이동한다.
            bucket_index = bucket_index + 1       # 다음 버킷으로 이동한다.
        
        return result                         # 키 목록 list를 반환한다.



    def _create_buckets(self, capacity):  # 버킷 배열을 새로 만든다.
        buckets = []                      # 버킷을 담을 빈 Python list를 만든다.
        index = 0                         # 0번 버킷부터 채운다.
        while index < capacity:           # 필요한 버킷 개수만큼 반복한다.
            buckets.append(DoublyLinkedList())  # 각 버킷은 체이닝용 연결 리스트다.
            index = index + 1             # 다음 버킷 위치로 이동한다.
        return buckets                    # 완성된 버킷 배열을 반환한다.



    # 🔥 해시 함수! = 문자열 키를 숫자로 바꾸는 직접 만든 해시 함수다.
    def _hash(self, key): 
        value = 0                   # 해시 계산값을 0에서 시작한다.
        index = 0                   # 문자열 첫 글자부터 계산한다.
        while index < len(key):     # 문자열 길이만큼 반복한다.
            value = (value * 31 + ord(key[index])) & 0x7fffffff  # 이전 값과 글자 코드를 섞는다.
                # 왜 31을 곱할까? / 31은 소수이고, 곱셈 결과가 잘 퍼지게 만드는 역할을 한다.
                # 0x7fffffff는 16진수이며 10진수로는 2,147,483,647  /  0부터 2,147,483,647 사이의 값으로 제한
            index = index + 1       # 다음 글자로 이동한다.
        return value                # 계산된 해시 숫자를 반환한다.


    # ==========================================================================
    # 찾기 함수
    def _bucket_index(self, key):                    # 키가 들어갈 버킷 번호를 계산한다.
        return self._hash(key) % self._capacity      # '해시값'을 '현재 버킷 개수'로 나눈 '나머지'를 쓴다.

    def _bucket_for_key(self, key):                  # 키가 들어갈 실제 버킷을 꺼낸다.
        return self._buckets[self._bucket_index(key)]  # Python list에서 계산된 버킷 번호의 연결 리스트를 반환한다.

    def _find_node(self, key):              # 키가 들어 있는 연결 리스트 노드를 찾는다.
        bucket = self._bucket_for_key(key)  # 키가 있을 가능성이 있는 버킷을 찾는다.
        node = bucket.head                  # 버킷 첫 노드부터 검사한다.
        while node is not None:             # 버킷 끝까지 반복한다.
            if node.data.key == key:        # 현재 노드의 키가 찾는 키인지 확인한다.
                return node                 # 찾은 노드를 반환한다.
            node = node.next                # 다음 노드로 이동한다.
        return None                         # 찾지 못하면 None을 반환한다.
    # ==========================================================================



    def _put_new_entry(self, key, value):   # 새 키와 값을 버킷에 추가한다.
        bucket = self._bucket_for_key(key)  # 새 키가 들어갈 버킷을 찾는다.
        
        bucket.insert_front(HashEntry(key, value))  # 버킷 연결 리스트 앞에 새 엔트리를 넣는다.
        
        self._size = self._size + 1  # 전체 저장 개수를 1 늘린다.



    def _resize(self, new_capacity):  # 버킷 개수를 늘리고 기존 데이터를 다시 배치한다.
        old_buckets = self._buckets  # 기존 버킷 배열을 잠깐 저장한다.
        old_capacity = self._capacity  # 기존 버킷 개수를 잠깐 저장한다.
        self._capacity = new_capacity  # 새 버킷 개수로 바꾼다.
        self._buckets = self._create_buckets(self._capacity)  # 새 버킷 배열을 만든다.
        self._size = 0  # 다시 넣으면서 개수를 새로 세기 위해 0으로 둔다.
        bucket_index = 0  # 기존 첫 버킷부터 옮긴다.
        while bucket_index < old_capacity:  # 기존 모든 버킷을 검사한다.
            bucket = old_buckets[bucket_index]  # Python list에서 기존 버킷 하나를 꺼낸다.
            node = bucket.head  # 기존 버킷의 첫 노드부터 본다.
            while node is not None:  # 기존 버킷의 모든 엔트리를 옮긴다.
                self._put_new_entry(node.data.key, node.data.value)  # 새 버킷 구조에 다시 저장한다.
                node = node.next  # 다음 노드로 이동한다.
            bucket_index = bucket_index + 1  # 다음 기존 버킷으로 이동한다.
