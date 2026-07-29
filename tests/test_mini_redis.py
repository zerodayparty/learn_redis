import unittest  # Python 기본 테스트 도구를 가져온다.

from mini_redis.cli import MiniRedis  # 테스트할 Mini Redis 실행기를 가져온다.
from mini_redis.doubly_linked_list import DoublyLinkedList  # 노드 주소 유지 동작을 검사할 DLL을 가져온다.
from mini_redis.min_heap import MinHeap  # 힙 내부 저장소가 list인지 검사할 최소 힙을 가져온다.


class Clock:  # 테스트에서 시간을 마음대로 움직이기 위한 가짜 시계다.
    def __init__(self):  # 가짜 시계를 만든다.
        self.current = 100.0  # 시작 시간을 100초로 정한다.

    def now(self):  # 현재 가짜 시간을 반환한다.
        return self.current  # 저장된 현재 시간을 돌려준다.

    def advance(self, seconds):  # 가짜 시간을 앞으로 움직인다.
        self.current = self.current + seconds  # 현재 시간에 원하는 초를 더한다.


class MiniRedisTest(unittest.TestCase):  # Mini Redis 전체 기능 테스트 묶음이다.
    def test_hash_map_points_to_lru_node_containing_entry(self):  # 목표 참조 구조가 만들어졌는지 확인한다.
        redis = MiniRedis()  # 내부 구조를 확인할 새 Mini Redis를 만든다.
        self.assertEqual(redis.execute("SET user:123 Alice"), "OK")  # 확인할 데이터를 저장한다.
        lru_node = redis._store._data.get("user:123")  # Hash Map에서 저장된 값을 직접 꺼낸다.
        self.assertIs(lru_node, redis._store._lru.head)  # Hash Map의 값이 실제 LRU Head 노드여야 한다.
        self.assertEqual(lru_node.data.key, "user:123")  # LRU 노드의 Entry에 키가 있어야 한다.
        self.assertEqual(lru_node.data.value, "Alice")  # LRU 노드의 Entry에 값이 있어야 한다.
        self.assertIsNone(lru_node.data.expire_at)  # 처음 저장한 Entry에는 TTL이 없어야 한다.
        self.assertFalse(hasattr(lru_node.data, "lru_node"))  # Entry가 LRU 노드를 다시 가리키는 역참조는 없어야 한다.
        self.assertEqual(redis.execute("DEL user:123"), "(integer) 1")  # 같은 키를 DEL로 삭제한다.
        self.assertIsNone(redis._store._data.get("user:123"))  # Hash Map에서 키와 노드 주소가 사라져야 한다.
        self.assertEqual(redis._store._lru.size(), 0)  # LRU DLL에서도 노드가 사라져야 한다.
        self.assertIsNone(lru_node.prev)  # 삭제된 노드의 이전 연결이 끊겨야 한다.
        self.assertIsNone(lru_node.next)  # 삭제된 노드의 다음 연결이 끊겨야 한다.

    def test_hash_map_resize_preserves_lru_node_identity(self):  # 버킷 확장 뒤에도 LRU 노드 주소가 유지되는지 확인한다.
        redis = MiniRedis()  # Hash Map 확장을 검사할 새 Mini Redis를 만든다.
        self.assertIsInstance(redis._store._data._buckets, list)  # 보너스 동적 배열 대신 Python list를 쓰는지 확인한다.
        self.assertEqual(redis.execute("SET key:0 value:0"), "OK")  # 주소를 기억할 첫 데이터를 저장한다.
        first_node = redis._store._data.get("key:0")  # 첫 데이터의 LRU 노드 주소를 기억한다.
        number = 1  # 다음에 저장할 키 번호를 1부터 시작한다.
        while number <= 6:  # 7개가 되면 기본 버킷 8개의 로드 팩터가 0.75를 넘는다.
            command = "SET key:" + str(number) + " value:" + str(number)  # 번호별 SET 명령을 만든다.
            self.assertEqual(redis.execute(command), "OK")  # 데이터를 저장해 Hash Map 확장을 발생시킨다.
            number = number + 1  # 다음 키 번호로 이동한다.
        self.assertEqual(redis._store._data._capacity, 16)  # Hash Map 버킷이 8개에서 16개로 늘어나야 한다.
        self.assertIs(redis._store._data.get("key:0"), first_node)  # 확장 뒤에도 같은 LRU 노드 주소여야 한다.
        self.assertEqual(first_node.data.value, "value:0")  # 같은 노드 안의 Entry 값도 보존되어야 한다.

    def test_move_to_front_preserves_node_identity(self):  # 이동 전후 같은 노드 주소인지 확인한다.
        linked_list = DoublyLinkedList()  # 주소 유지 여부를 검사할 빈 DLL을 만든다.
        oldest = linked_list.insert_back("oldest")  # 가장 오래된 노드를 Tail에 넣는다.
        newest = linked_list.insert_front("newest")  # 최신 노드를 Head에 넣는다.
        moved = linked_list.move_to_front(oldest)  # Tail 노드를 Head로 이동한다.
        self.assertIs(moved, oldest)  # 반환된 노드가 새 노드가 아닌 기존 노드여야 한다.
        self.assertIs(linked_list.head, oldest)  # 기존 Tail 노드가 실제 Head가 되어야 한다.
        self.assertIs(linked_list.tail, newest)  # 기존 Head 노드는 Tail이 되어야 한다.
        self.assertIs(linked_list.head.next, linked_list.tail)  # Head의 next가 Tail을 가리켜야 한다.
        self.assertIs(linked_list.tail.prev, linked_list.head)  # Tail의 prev가 Head를 가리켜야 한다.
        self.assertEqual(linked_list.size(), 2)  # 이동은 삭제나 추가가 아니므로 크기는 그대로여야 한다.

    def test_get_moves_same_hash_map_node_to_lru_head(self):  # GET이 같은 노드를 Head로 이동하는지 확인한다.
        redis = MiniRedis()  # LRU 이동을 검사할 새 Mini Redis를 만든다.
        self.assertEqual(redis.execute("SET first 1"), "OK")  # 먼저 사용할 첫 번째 키를 저장한다.
        first_node = redis._store._data.get("first")  # 첫 번째 키의 LRU 노드 주소를 기억한다.
        self.assertEqual(redis.execute("SET second 2"), "OK")  # 두 번째 키를 저장해 first를 오래된 값으로 만든다.
        self.assertIs(redis._store._lru.tail, first_node)  # first 노드가 Tail에 있는지 확인한다.
        self.assertEqual(redis.execute("GET first"), '"1"')  # first를 조회해 최신 값으로 이동시킨다.
        self.assertIs(redis._store._data.get("first"), first_node)  # Hash Map의 노드 주소가 바뀌지 않아야 한다.
        self.assertIs(redis._store._lru.head, first_node)  # 같은 first 노드가 Head로 이동해야 한다.

    def test_min_heap_uses_python_list(self):  # Min-Heap 내부 저장소가 요청한 list인지 확인한다.
        heap = MinHeap()  # 빈 최소 힙을 만든다.
        heap.push(20, "later")  # 나중에 만료되는 값을 넣는다.
        heap.push(10, "earlier")  # 먼저 만료되는 값을 넣는다.
        self.assertIsInstance(heap._items, list)  # 힙 내부 저장소가 Python list여야 한다.
        self.assertEqual(heap.peek(), (10, "earlier"))  # 가장 빠른 만료 값이 0번 위치에서 보여야 한다.

    def test_string_commands(self):  # 기본 String 명령어가 동작하는지 확인한다.
        redis = MiniRedis()  # 새 Mini Redis를 만든다.
        self.assertEqual(redis.execute('SET name "Alice"'), "OK")  # SET이 OK를 반환하는지 확인한다.
        self.assertEqual(redis.execute("GET name"), '"Alice"')  # GET이 저장된 값을 반환하는지 확인한다.
        self.assertEqual(redis.execute("EXISTS name"), "(integer) 1")  # EXISTS가 존재하는 키를 1로 반환하는지 확인한다.
        self.assertEqual(redis.execute("DBSIZE"), "(integer) 1")  # DBSIZE가 키 개수 1을 반환하는지 확인한다.
        self.assertEqual(redis.execute("DEL name"), "(integer) 1")  # DEL이 삭제 성공 1을 반환하는지 확인한다.
        self.assertEqual(redis.execute("GET name"), "(nil)")  # 삭제 후 GET이 nil을 반환하는지 확인한다.
        self.assertEqual(redis.execute("EXISTS name"), "(integer) 0")  # 삭제 후 EXISTS가 0을 반환하는지 확인한다.

    def test_lru_eviction_and_memory_info(self):  # 메모리 제한과 LRU 제거를 확인한다.
        redis = MiniRedis()  # 새 Mini Redis를 만든다.
        self.assertEqual(redis.execute("CONFIG SET maxmemory 30"), "OK")  # 최대 메모리를 30바이트로 설정한다.
        self.assertEqual(redis.execute('SET user:1 "Alice"'), "OK")  # 첫 번째 사용자를 저장한다.
        self.assertEqual(redis.execute('SET user:2 "Bob"'), "OK")  # 두 번째 사용자를 저장한다.
        self.assertEqual(redis.execute('SET user:3 "Charlie"'), "OK")  # 세 번째 저장에서 LRU 제거가 일어난다.
        self.assertEqual(redis.execute("GET user:1"), "(nil)")  # 가장 오래된 user:1이 제거되었는지 확인한다.
        expected = "used_memory:22\nmaxmemory:30\nevicted_keys:1"  # 예상 메모리 정보 세 줄을 저장한다.
        actual = redis.execute("INFO memory")  # 실제 메모리 정보를 실행해서 가져온다.
        self.assertEqual(actual, expected)  # 실제 결과와 예상 결과가 같은지 확인한다.
        keys_output = redis.execute("KEYS")  # 남은 키 목록을 가져온다.
        self.assertIn('"user:2"', keys_output)  # user:2가 남아 있는지 확인한다.
        self.assertIn('"user:3"', keys_output)  # user:3이 남아 있는지 확인한다.

    def test_single_entry_oom_does_not_save(self):  # 단일 엔트리가 제한보다 큰 경우 저장하지 않는지 확인한다.
        redis = MiniRedis()  # 새 Mini Redis를 만든다.
        self.assertEqual(redis.execute("CONFIG SET maxmemory 5"), "OK")  # 최대 메모리를 5바이트로 설정한다.
        expected = "(error) OOM command not allowed when used_memory > 'maxmemory'"  # 예상 OOM 에러 문자열을 저장한다.
        actual = redis.execute("SET abc def")  # 6바이트 엔트리 저장을 실행한다.
        self.assertEqual(actual, expected)  # 실제 결과가 예상 OOM 에러와 같은지 확인한다.
        self.assertEqual(redis.execute("GET abc"), "(nil)")  # OOM이 난 키가 저장되지 않았는지 확인한다.

    def test_ttl_expiration(self):  # TTL 설정과 만료 삭제를 확인한다.
        clock = Clock()  # 가짜 시계를 만든다.
        redis = MiniRedis(clock.now)  # 가짜 시계를 쓰는 Mini Redis를 만든다.
        self.assertEqual(redis.execute("SET token abc"), "OK")  # token 키를 저장한다.
        self.assertEqual(redis.execute("EXPIRE token 3"), "(integer) 1")  # token에 3초 TTL을 건다.
        clock.advance(1)  # 시간을 1초 앞으로 움직인다.
        self.assertEqual(redis.execute("TTL token"), "(integer) 2")  # 남은 TTL이 2초인지 확인한다.
        clock.advance(3)  # 시간을 3초 더 앞으로 움직인다.
        self.assertEqual(redis.execute("GET token"), "(nil)")  # 만료된 키는 GET에서 nil인지 확인한다.
        self.assertEqual(redis.execute("TTL token"), "(integer) -2")  # 삭제된 키 TTL은 -2인지 확인한다.

    def test_set_clears_existing_ttl(self):  # SET 덮어쓰기가 기존 TTL을 지우는지 확인한다.
        clock = Clock()  # 가짜 시계를 만든다.
        redis = MiniRedis(clock.now)  # 가짜 시계를 쓰는 Mini Redis를 만든다.
        self.assertEqual(redis.execute("SET session old"), "OK")  # session 키를 저장한다.
        self.assertEqual(redis.execute("EXPIRE session 2"), "(integer) 1")  # session에 TTL을 건다.
        self.assertEqual(redis.execute("SET session new"), "OK")  # 같은 키를 SET으로 덮어쓴다.
        self.assertEqual(redis.execute("TTL session"), "(integer) -1")  # SET 후 TTL이 사라졌는지 확인한다.
        clock.advance(3)  # 예전 TTL보다 긴 시간을 보낸다.
        self.assertEqual(redis.execute("GET session"), '"new"')  # TTL이 지워져 값이 남아 있는지 확인한다.

    def test_errors(self):  # 요구사항의 에러 출력을 확인한다.
        redis = MiniRedis()  # 새 Mini Redis를 만든다.
        integer_error = "(error) ERR value is not an integer or out of range"  # 예상 정수 에러 문자열을 저장한다.
        self.assertEqual(redis.execute("CONFIG SET maxmemory abc"), integer_error)  # 정수 파싱 실패 에러를 확인한다.
        argument_error = "(error) ERR wrong number of arguments for 'GET' command"  # 예상 인자 개수 에러를 저장한다.
        self.assertEqual(redis.execute("GET"), argument_error)  # 인자 개수 오류를 확인한다.
        self.assertEqual(redis.execute("HELLO"), "(error) ERR unknown command 'HELLO'")  # 모르는 명령어 오류를 확인한다.


if __name__ == "__main__":  # 이 테스트 파일을 직접 실행했는지 확인한다.
    unittest.main()  # 직접 실행된 경우 unittest를 시작한다.
