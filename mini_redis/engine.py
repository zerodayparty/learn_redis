import time  # 현재 시간을 알기 위해 표준 time 모듈을 가져온다.

from mini_redis.hash_map import HashMap  # 직접 만든 해시맵을 가져온다.
from mini_redis.doubly_linked_list import DoublyLinkedList  # 직접 만든 이중 연결 리스트를 가져온다.
from mini_redis.min_heap import MinHeap  # 직접 만든 최소 힙을 가져온다.


class Entry:  # Redis에 저장되는 데이터 한 개를 표현한다.
    def __init__(self, key, value):  # 키와 값을 받아 엔트리를 만든다.
        self.key = key  # 엔트리의 키를 저장한다.
        self.value = value  # 엔트리의 문자열 값을 저장한다.
        self.expire_at = None  # 만료 시간이 없다는 뜻으로 None을 저장한다.


class MiniRedisEngine:  # Mini Redis의 핵심 데이터 처리 엔진이다.
    def __init__(self, time_func=None):  # 시간 함수를 선택해서 저장소를 만든다.
        self._data = HashMap()  # key에서 LRU 노드 주소를 찾는 직접 만든 해시맵이다.
        self._lru = DoublyLinkedList()  # Entry를 담고 가장 최근 사용 노드를 앞에 두는 LRU 리스트다.
        self._ttl_heap = MinHeap()  # 가장 빨리 만료될 키를 찾는 최소 힙이다.
        
        self._used_memory = 0  # key와 value 문자열 바이트 합계를 저장한다.
        self._maxmemory = 0  # 0이면 메모리 제한이 없다는 뜻이다.
        self._evicted_keys = 0  # LRU 때문에 제거된 키 개수를 저장한다.
        
        self._time_func = time_func  # 테스트에서 시간을 조절할 수 있게 시간 함수를 저장한다.
        
        if self._time_func is None:  # 외부에서 시간 함수를 주지 않았다면 기본값이 필요하다.
            self._time_func = time.time  # 실제 현재 시간을 알려주는 함수를 사용한다.


    # SET
    def set_value(self, key, value):  # SET 명령의 실제 저장 작업을 처리한다.
        self.purge_expired()  # 먼저 만료된 키들을 정리한다.
        
        # SET 인자로 key, value를 받았다.
        # 새 key-value가 차지할 공식 메모리를 계산한다.
        new_memory = self._entry_memory(key, value)  
        # len(key.encode("utf-8")) + len(value.encode("utf-8"))  # UTF-8 바이트 길이를 더해서 return한다.
        # UTF-8 이므로 영어와 숫자는 1, 한국어는 3 바이트의 공간을 차지함.
        
        if self._maxmemory > 0 and new_memory > self._maxmemory:    # 단일 엔트리 자체가 제한보다 크면 저장할 수 없다.
            return "OOM"                                            # 메모리 초과 상황이라고 알려준다.
        
        
        # 이미 있는지 hash를 통해 찾아보고 있으면 '옵션1', 없으면 '옵션2'
        lru_node = self._data.get(key)  # Hash Map에서 기존 LRU 노드 주소를 찾는다.
        
        # 옵션 1: 기존 LRU 노드가 있으면 덮어쓰기 흐름이다.
        if lru_node is not None:  
            entry = lru_node.data  # LRU 노드 안에서 실제 Entry를 꺼낸다.
            self._used_memory = self._used_memory - self._entry_memory(entry.key, entry.value)  # 기존 메모리 사용량을 뺀다.
            entry.value = value  # 기존 값을 새 값으로 바꾼다.
            entry.expire_at = None  # SET으로 덮어썼으므로 기존 TTL을 없앤다.
            self._lru.move_to_front(lru_node)  # 같은 LRU 노드를 가장 최근 사용 위치로 옮긴다.
            self._used_memory = self._used_memory + new_memory  # 새 메모리 사용량을 더한다.
        
        # 옵션 2: 기존 키가 없으면 새로 저장하는 흐름이다.
        else:  
            entry = Entry(key, value)  # 새 key-value를 담은 Entry를 만든다.
            lru_node = self._lru.insert_front(entry)  # Entry를 담은 LRU 노드를 Head에 넣는다.
            self._data.put(key, lru_node)  # Hash Map에 key와 LRU 노드 주소를 저장한다.
            self._used_memory = self._used_memory + new_memory  # 새 메모리 사용량을 더한다.
        
        # 🔥 SET 완료 후 메모리 초과 검사
        # ⚠️ 왜 SET insert 전에 미리 계산을 하는 로직이 아닌가? 
            # = 요구사항이 “SET 이후 전체 메모리가 초과하면 LRU를 제거한다”라고 정했기 때문이다.
            # 문제가 된다면 SET 하기 전에 미리 계산하는 쪽으로 바꿀 수 있다!!!
        self._evict_until_within_limit()  # 메모리 제한을 넘으면 LRU부터 제거한다.
        
        return "OK"  # 정상 저장되었다고 알려준다.


    # GET
    def get_value(self, key):  # GET 명령의 실제 조회 작업을 처리한다.
        self.purge_expired()  # 먼저 만료된 키들을 정리한다.
        
        lru_node = self._data.get(key)  # Hash Map에서 키에 해당하는 LRU 노드를 찾는다.
        
        if lru_node is None:  # LRU 노드가 없으면 반환할 값도 없다.
            return None  # Redis의 nil에 해당하는 None을 반환한다.
        
        self._lru.move_to_front(lru_node)  # 주소를 유지한 같은 노드를 가장 최근 사용 위치로 옮긴다.
        return lru_node.data.value  # LRU 노드의 Entry에 저장된 문자열 값을 반환한다.


    # DEL
    def delete_key(self, key):              # DEL 명령의 실제 삭제 작업을 처리한다.
        self.purge_expired()                # 먼저 만료된 키들을 정리한다.

        if self._delete_key(key, False):    # 키 삭제가 실제로 되었는지 확인한다.
            return 1                        # 삭제 성공이면 Redis 스타일 정수 1을 뜻한다.

        return 0                            # 삭제할 키가 없으면 Redis 스타일 정수 0을 뜻한다.


    # EXISTS
    def exists(self, key):          # EXISTS 명령의 실제 존재 확인을 처리한다.
        self.purge_expired()        # 먼저 만료된 키들을 정리한다.

        if self._data.contains(key):    # 해시맵에 키가 있으면 존재한다.
            return 1                    # 존재한다는 뜻으로 1을 반환한다.

        return 0                        # 존재하지 않는다는 뜻으로 0을 반환한다.


    # DBSIZE
    def dbsize(self):               # DBSIZE 명령의 실제 개수 조회를 처리한다.
        self.purge_expired()        # 먼저 만료된 키들을 정리한다.
        return self._data.size()    # 현재 저장된 키 개수를 반환한다.


    # KEYS
    def keys(self):                 # KEYS 명령의 실제 키 목록 조회를 처리한다.
        self.purge_expired()        # 먼저 만료된 키들을 정리한다.
      
        return self._data.keys()    # 해시맵의 모든 키를 Python list로 반환한다.


    # CONFIG SET maxmemory
    def set_maxmemory(self, bytes_value):   # CONFIG SET maxmemory 명령의 실제 설정을 처리한다.
        self.purge_expired()                # 먼저 만료된 키들을 정리한다.
        
        self._maxmemory = bytes_value       # 새 메모리 제한값을 저장한다.
        
        self._evict_until_within_limit()    # 새 제한을 넘는 데이터가 있으면 LRU로 줄인다.


    # INFO memory
    def info_memory(self):                  # INFO memory 명령의 실제 메모리 정보 조회를 처리한다.
        self.purge_expired()                # 먼저 만료된 키들을 정리한다.
        
        return self._used_memory, self._maxmemory, self._evicted_keys  # 사용량, 제한, 제거 개수를 반환한다.


    # ========================================================================

    # EXPIRE
    def expire(self, key, seconds):         # EXPIRE 명령의 실제 TTL 설정을 처리한다.
        self.purge_expired()                # 먼저 만료된 키들을 정리한다.

        lru_node = self._data.get(key)      # Hash Map에서 만료 시간을 걸 LRU 노드를 찾는다.

        if lru_node is None:                # LRU 노드가 없으면 TTL을 걸 수 없다.
            return 0                        # 실패 의미로 0을 반환한다.

        if seconds <= 0:                    # 0초 이하라면 즉시 만료 처리한다.
            self._delete_key(key, False)    # 해당 키를 바로 삭제한다.
            return 1                        # 존재하던 키를 처리했으므로 1을 반환한다.

        entry = lru_node.data               # LRU 노드 안에서 TTL을 기록할 Entry를 꺼낸다.

        expire_at = self._time_func() + seconds  # 현재 시간에 초를 더해 만료 시각을 만든다.

        entry.expire_at = expire_at         # 엔트리에 만료 시각을 저장한다.

        self._ttl_heap.push(expire_at, key)  # 힙에도 만료 정보를 추가한다.

        return 1  # TTL 설정 성공 의미로 1을 반환한다.


    # TTL
    def ttl(self, key):  # TTL 명령의 실제 남은 시간 조회를 처리한다.
        self.purge_expired()  # 먼저 만료된 키들을 정리한다.
        
        lru_node = self._data.get(key)  # Hash Map에서 TTL을 조회할 LRU 노드를 찾는다.
        
        if lru_node is None:  # LRU 노드가 없으면 Redis 규칙상 -2다.
            return -2  # 키 없음 값을 반환한다.
        entry = lru_node.data  # LRU 노드 안에서 TTL을 가진 Entry를 꺼낸다.
        
        if entry.expire_at is None:  # 키는 있지만 만료 시간이 없으면 Redis 규칙상 -1이다.
            return -1  # TTL 없음 값을 반환한다.
        remaining = entry.expire_at - self._time_func()  # 만료 시각에서 현재 시간을 빼 남은 초를 구한다.
        
        if remaining <= 0:  # 이미 만료되었다면 삭제해야 한다.
            self._delete_key(key, False)  # 만료된 키를 삭제한다.
            return -2  # 삭제 후에는 키 없음과 같으므로 -2를 반환한다.
        
        return int(remaining)  # 남은 초를 정수로 내려서 반환한다.


    # 시간 만료된 키 정리
    def purge_expired(self):    # 힙을 보며 이미 만료된 키들을 정리한다.
        now = self._time_func()  # 현재 시간을 한 번 읽는다.
        
        item = self._ttl_heap.peek()  # 가장 빨리 만료되는 힙 아이템을 본다. (expire_at, key) 튜플이다.
        
        while item is not None and item[0] <= now:  # item[0]이 expire_at이다. 만료된 아이템이 남아 있으면 반복한다.
            
            item = self._ttl_heap.pop()  # 만료 후보를 힙에서 꺼낸다. 역시 (expire_at, key) 튜플이다.

            expire_at = item[0]  # 튜플의 첫 번째 값이 만료 시각이다.
            key = item[1]  # 튜플의 두 번째 값이 키 이름이다.
            
            lru_node = self._data.get(key)  # Hash Map에 아직 같은 키의 LRU 노드가 있는지 확인한다.
        
            if lru_node is not None:  # LRU 노드가 남아 있을 때만 Entry를 확인한다.
                entry = lru_node.data  # LRU 노드 안에서 현재 Entry를 꺼낸다.
        
                if entry.expire_at == expire_at:  # 현재 TTL과 힙 TTL이 같을 때만 진짜 만료다.
                    self._delete_key(key, False)  # 진짜 만료된 키를 삭제한다.
        
            item = self._ttl_heap.peek()  # 다음 만료 후보를 다시 확인한다.


    def _delete_key(self, key, count_eviction):  # 내부에서 키 하나를 삭제한다.
        lru_node = self._data.remove(key)  # Hash Map에서 LRU 노드 주소를 제거하고 가져온다.

        if lru_node is None:  # 삭제할 LRU 노드가 없으면 실패다.
            return False  # 삭제하지 못했다고 알려준다.

        entry = lru_node.data  # 삭제할 LRU 노드 안에서 실제 Entry를 꺼낸다.

        self._lru.remove_node(lru_node)  # LRU 리스트에서 같은 노드를 제거한다.

        self._used_memory = self._used_memory - self._entry_memory(entry.key, entry.value)  # 공식 메모리 사용량을 줄인다.

        if count_eviction:  # LRU 제거로 삭제된 경우에만 카운트를 올린다.
            self._evicted_keys = self._evicted_keys + 1  # 제거된 키 개수를 1 늘린다.

        return True  # 삭제 성공을 알려준다.


    def _evict_until_within_limit(self):  # 메모리 사용량이 제한 이하가 될 때까지 LRU를 지운다.

        while self._maxmemory > 0 and self._used_memory > self._maxmemory:  # 제한이 있고 사용량이 초과한 동안 반복한다.
            oldest = self._lru.tail  # 가장 오래 사용되지 않은 키는 LRU 리스트의 tail이다.

            if oldest is None:  # 지울 키가 없으면 더 할 수 없다.
                return  # 제거 작업을 멈춘다.

            self._delete_key(oldest.data.key, True)  # Tail Entry의 키를 삭제하고 eviction 카운트를 올린다.


    def _entry_memory(self, key, value):  # 요구사항 공식대로 key와 value의 바이트 길이를 계산한다.
        return len(key.encode("utf-8")) + len(value.encode("utf-8"))  # UTF-8 바이트 길이를 더해서 반환한다.
