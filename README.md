# 🟩 Mini Redis 구축  

<br>

## 🟢 Redis란 무엇인가?  

Redis는 Remote Dictionary Server의 줄임말이다. Key와 Value를 한 쌍으로 저장하고, Key를 사용해 Value를 빠르게 찾는 데이터 저장소다.  

일반적인 데이터베이스가 데이터를 디스크에 저장하는 것과 달리 Redis는 데이터를 주로 메모리에 저장한다. 메모리는 디스크보다 빠르기 때문에 Redis는 캐시, 로그인 세션, 실시간 순위, 작업 대기열처럼 데이터를 빠르게 저장하고 조회해야 하는 곳에서 사용된다.  

예를 들어 Redis에 사용자 이름을 저장하고 조회하는 방식은 다음과 같다.  

```txt
SET username Alice  
GET username  
```

`username`이 Key이고 `Alice`가 Value다. Redis는 Key를 이용해 연결된 Value를 빠르게 찾는다.  



<br><br>

## 🟢 이 프로젝트에서는 Redis를 어떻게 구현했는가?  

이 프로젝트는 Redis의 모든 기능을 그대로 복제하지 않는다. Redis의 핵심 동작을 직접 이해하기 위해 문자열을 저장하는 학습용 Mini Redis를 Python으로 구현했다.  

사용자가 Terminal에 Redis 형식의 명령어를 입력하면 `cli.py`가 명령어를 해석하고 `engine.py`가 실제 저장, 조회, 삭제, 만료, 메모리 관리를 수행한다.  

```txt
사용자 명령어  
    ↓  
cli.py에서 명령어와 인자 해석  
    ↓  
engine.py에서 명령에 맞는 작업 실행  
    ↓  
직접 만든 Hash Map, 이중 연결 리스트, 최소 힙 사용  
    ↓  
Redis 형식으로 결과 출력  
```

각 자료구조가 담당하는 역할은 다음과 같다.  

| 자료구조 | 이 프로젝트에서 하는 일 |  
| --- | --- |  
| Hash Map | Key가 저장될 버킷을 계산하고, Key를 통해 해당 데이터의 LRU 노드를 찾는다. |  
| Doubly Linked List | 최근에 사용한 Key는 앞쪽에 두고, 가장 오래 사용하지 않은 Key는 뒤쪽에 둔다. |  
| Min Heap | TTL이 설정된 Key 중 가장 먼저 만료될 Key를 빠르게 찾는다. |  

사용할 수 있는 기능은 다음과 같다.  

- `SET`, `GET`, `DEL`로 문자열 데이터를 저장하고 조회하고 삭제한다.  
- `EXISTS`, `KEYS`, `DBSIZE`로 현재 저장 상태를 확인한다.  
- `EXPIRE`, `TTL`로 Key의 만료 시간을 관리한다.  
- `CONFIG SET maxmemory`로 사용할 수 있는 메모리를 제한한다.  
- 메모리가 부족하면 LRU(Least Recently Used, 가장 오래 사용하지 않은 데이터)부터 제거한다.  
- 단일 데이터가 메모리 제한보다 크면 OOM(Out Of Memory, 메모리 부족) 오류를 반환한다.  

실제 Redis와 이 프로젝트의 차이는 다음과 같다.  

| 구분 | 실제 Redis | 이 프로젝트의 Mini Redis |  
| --- | --- | --- |  
| 실행 방식 | 네트워크로 여러 클라이언트가 접속하는 서버 | 한 Terminal에서 명령어를 입력하는 CLI |  
| 데이터 타입 | String, List, Set, Hash 등 여러 타입 지원 | String 타입만 지원 |  
| 데이터 저장 | 메모리 저장과 영구 저장 기능 지원 | 메모리에만 저장하며 종료하면 사라짐 |  
| 구현 목적 | 실제 서비스에서 사용하는 데이터 저장소 | Redis 내부 자료구조와 동작을 배우는 학습 프로젝트 |  



<br><br>

## 🟢 프로젝트 파일 구조  

```txt
learn_redis/  
├── main.py                         CLI 시작점  
├── mini_redis/  
│   ├── cli.py                     명령어 파싱과 Redis 스타일 출력  
│   ├── engine.py                  데이터, LRU, TTL, 메모리 관리 통합  
│   ├── hash_map.py                체이닝 Hash Map  
│   ├── doubly_linked_list.py       LRU와 Hash Map 버킷에 사용하는 이중 연결 리스트  
│   └── min_heap.py                TTL 만료 시각을 관리하는 최소 힙  
├── tests/  
│   └── test_mini_redis.py          전체 기능 단위 테스트  
├── docs/  
│   └── requirement.md              원본 과제 요구사항  
├── pyproject.toml                  프로젝트와 Python 버전 설정  
├── uv.lock                         재현 가능한 uv 실행 환경 잠금 파일  
└── README.md                       실행법과 동작 원리 문서  
```




<br><br>

## 🟢 프로젝트에서 구현한 명령어  

| 분류 | 명령어 | 역할 |  
| --- | --- | --- |
| 데이터 저장 | `SET key value` | 문자열 Key와 Value를 저장하거나 덮어쓴다. |  
| 데이터 조회 | `GET key` | Key에 연결된 Value를 조회한다. |  
| 데이터 삭제 | `DEL key` | Key와 연결된 데이터, LRU 정보, TTL 정보를 삭제한다. |  
| 존재 확인 | `EXISTS key` | Key가 존재하면 `1`, 없으면 `0`을 반환한다. |  
| 전체 개수 | `DBSIZE` | 현재 살아 있는 Key 개수를 반환한다. |  
| 전체 목록 | `KEYS` | 현재 살아 있는 모든 Key를 출력한다. 패턴 검색은 구현하지 않았다. |  
| 메모리 제한 | `CONFIG SET maxmemory bytes` | 저장소가 사용할 수 있는 최대 메모리를 바이트 단위로 설정한다. |  
| 메모리 확인 | `INFO memory` | 사용량, 제한, LRU 제거 횟수를 출력한다. |  
| 만료 설정 | `EXPIRE key seconds` | Key가 몇 초 뒤 만료될지 설정한다. |  
| 만료 조회 | `TTL key` | Key가 만료될 때까지 남은 초를 반환한다. |  

<br><br>

## 🟢 실행 전 준비  

### 🟡 설치 상태 확인  

```bash
uv --version  
python3 --version  
```

- `uv --version`은 `uv`가 설치되어 있는지와 버전을 확인한다.  
- `python3 --version`은 Python 3의 버전을 확인한다.  
- 이 프로젝트의 `pyproject.toml`은 Python `3.8` 이상을 요구한다.  
- 외부 Python 패키지 의존성은 없지만, `uv.lock`과 동일한 실행 환경을 만들기 위해 `uv`를 사용한다.  



<br><br>

## 🟢 테스트 실행하기  

### 🟡 uv 환경에서 전체 테스트 실행  

```bash
uv run python -m unittest discover -s tests -v  
```

각 부분의 의미는 다음과 같다.  

| 부분 | 의미 |  
| --- | --- |
| `python -m unittest` | Python 기본 Unit Test 모듈을 실행한다. |  
| `discover` | 테스트 파일을 자동으로 찾는다. |  
| `-s tests` | Start Directory를 `tests` 폴더로 지정한다. |  
| `-v` | Verbose를 뜻하며 각 테스트 이름과 결과를 자세히 출력한다. |  

외부 의존성이 없으므로 현재 Python으로도 실행할 수 있다.  

```bash
python3 -m unittest discover -s tests -v  
```

현재 검증된 결과는 다음과 같다.  

```txt
Ran 11 tests  

OK  
```



<br><br>

## 🟢 Redis 실행 및 실습하기  

### 🟡 Redis 서버 실행  

```bash
uv sync  
uv run python main.py  
```

명령어의 의미는 다음과 같다.  

| 명령어 | 의미 |  
| --- | --- |
| `uv sync` | `pyproject.toml`과 `uv.lock`을 읽어 프로젝트 가상환경을 동일한 상태로 맞춘다. |  
| `uv run` | 프로젝트 가상환경 안에서 뒤의 명령어를 실행한다. |  
| `python main.py` | Python 인터프리터로 `main.py`를 실행한다. |  

실행되면 다음 입력 대기 문구가 나타난다.  

```txt
mini-redis>  
```

정확히 말하면 이 프로젝트는 네트워크 포트를 여는 실제 Redis 서버가 아니다. 한 Terminal 안에서 입력과 결과를 반복하는 REPL(Read-Eval-Print Loop, 읽기-실행-출력 반복) 프로그램이다.  

종료할 때는 다음 중 하나를 입력한다.  

```txt
exit  
```

```txt
quit  
```

### 🟡 SET key value  

`SET`은 Key와 Value를 저장한다. 성공하면 `OK`를 반환한다.  

```txt
mini-redis> SET name Alice  
OK  
mini-redis> SET city Seoul  
OK  
```

공백이 들어간 Value는 큰따옴표로 감싼다.  

```txt
mini-redis> SET name "Alice Kim"  
OK  
```

같은 Key를 다시 `SET`하면 기존 Value를 덮어쓰고 기존 TTL을 제거한다.  

```txt
mini-redis> SET name Alice  
OK  
mini-redis> SET name Bob  
OK  
mini-redis> GET name  
"Bob"  
mini-redis> TTL name  
(integer) -1  
```

### 🟡 GET key  

`GET`은 Key에 연결된 Value를 가져온다.  

```txt
mini-redis> SET name "Alice Kim"  
OK  
mini-redis> GET name  
"Alice Kim"  
```

Key가 없거나 이미 만료됐다면 `(nil)`을 반환한다.  

```txt
mini-redis> GET unknown  
(nil)  
```

조회에 성공한 Key는 LRU 목록의 가장 최근 사용 위치로 이동한다.  

### 🟡 DEL key  

`DEL`은 Key를 삭제한다.  

```txt
mini-redis> SET name Alice  
OK  
mini-redis> DEL name  
(integer) 1  
mini-redis> GET name  
(nil)  
```

- 실제로 삭제했다면 `(integer) 1`을 반환한다.  
- 삭제할 Key가 없다면 `(integer) 0`을 반환한다.  

```txt
mini-redis> DEL unknown  
(integer) 0  
```

### 🟡 EXISTS key / 평균 O(1)  

`EXISTS`는 Key의 존재 여부를 확인한다.  

```txt
mini-redis> SET name Alice  
OK  
mini-redis> EXISTS name  
(integer) 1  
mini-redis> EXISTS unknown  
(integer) 0  
```

직접 만든 Hash Map에서 Key가 들어갈 버킷을 계산하므로 평균 시간복잡도는 `O(1)`이다. 모든 Key가 같은 버킷에 충돌하는 최악의 경우에는 연결 리스트를 순회하므로 `O(n)`이 될 수 있다.  

### 🟡 KEYS / O(n)  

`KEYS`는 현재 저장된 모든 Key를 출력한다.  

```txt
mini-redis> SET name Alice  
OK  
mini-redis> SET city Seoul  
OK  
mini-redis> KEYS  
1. "name"  
2. "city"  
```

Hash Map의 모든 버킷과 엔트리를 확인하므로 시간복잡도는 `O(n)`이다. 출력 순서는 보장하지 않는다.  

Key가 하나도 없다면 다음과 같이 출력한다.  

```txt
mini-redis> KEYS  
(empty array)  
```

### 🟡 DBSIZE / O(1)  

`DBSIZE`는 현재 저장된 Key 개수를 반환한다.  

```txt
mini-redis> SET name Alice  
OK  
mini-redis> SET city Seoul  
OK  
mini-redis> DBSIZE  
(integer) 2  
```

만료된 Key를 먼저 정리한 뒤 Hash Map이 관리하는 크기를 반환한다.  

### 🟡 INFO memory  

`INFO memory`는 메모리 관련 세 값을 출력한다.  

```txt
mini-redis> INFO memory  
used_memory:0  
maxmemory:0  
evicted_keys:0  
```

| 출력 | 의미 |  
| --- | --- |
| `used_memory` | 현재 Key와 Value 문자열이 차지하는 UTF-8 바이트 합계다. |  
| `maxmemory` | 사용 가능한 최대 바이트다. `0`이면 무제한이다. |  
| `evicted_keys` | 메모리 제한 때문에 LRU 방식으로 제거된 Key의 누적 개수다. |  

메모리 사용량은 다음 공식으로 계산한다.  

```txt
한 엔트리의 메모리 = Key의 UTF-8 바이트 길이 + Value의 UTF-8 바이트 길이  
```

예를 들어 `SET abc def`는 다음과 같이 계산한다.  

```txt
abc = 3바이트  
def = 3바이트  
합계 = 6바이트  
```

자료구조의 노드, 포인터, 버킷 같은 내부 오버헤드는 과제 요구사항에 따라 계산하지 않는다.  

### 🟡 memory 제한하고, OOM 확인하기  

OOM은 Out Of Memory의 줄임말이며, 저장하려는 단일 엔트리 자체가 `maxmemory`보다 큰 상황이다.  

새로 프로그램을 실행한 뒤 다음 순서로 입력한다.  

```txt
mini-redis> CONFIG SET maxmemory 5  
OK  
mini-redis> SET abc def  
(error) OOM command not allowed when used_memory > 'maxmemory'  
mini-redis> GET abc  
(nil)  
mini-redis> INFO memory  
used_memory:0  
maxmemory:5  
evicted_keys:0  
```

`abc`와 `def`는 합계 `6바이트`이므로 제한 `5바이트`보다 크다.  

이 경우에는 다음과 같이 처리한다.  

1. 저장하기 전에 단일 엔트리의 크기가 제한보다 큰지 확인한다.  
2. 제한보다 크면 해당 엔트리를 저장하지 않는다.  
3. LRU 제거가 아니므로 `evicted_keys`도 증가하지 않는다.  
4. CLI가 OOM 오류를 출력한다.  

### 🟡 memory 제한하고, LRU 제거 확인  

LRU는 Least Recently Used의 줄임말이며, 가장 오랫동안 사용하지 않은 Key부터 제거하는 방식이다.  

이 실습에서는 `GET user:1`을 실행해 `user:1`을 최근 사용 Key로 바꾼다. 그다음 메모리를 초과시키면 `user:2`가 제거되는지 확인한다.  

새로 프로그램을 실행한 뒤 다음 순서로 입력한다.  

```txt
mini-redis> CONFIG SET maxmemory 30  
OK  
mini-redis> SET user:1 Alice  
OK  
mini-redis> SET user:2 Bob  
OK  
mini-redis> GET user:1  
"Alice"  
mini-redis> SET user:3 Charlie  
OK  
mini-redis> GET user:2  
(nil)  
mini-redis> GET user:1  
"Alice"  
mini-redis> GET user:3  
"Charlie"  
mini-redis> KEYS  
1. "user:1"  
2. "user:3"  
mini-redis> INFO memory  
used_memory:24  
maxmemory:30  
evicted_keys:1  
```

Key 출력 순서는 달라질 수 있지만 `user:1`과 `user:3`이 남아 있어야 한다.  

메모리 계산과 LRU 순서는 다음과 같다.  

| 엔트리 | 계산 | 사용량 |  
| --- | --- | --- |
| `user:1` + `Alice` | `6 + 5` | `11바이트` |  
| `user:2` + `Bob` | `6 + 3` | `9바이트` |  
| `user:3` + `Charlie` | `6 + 7` | `13바이트` |  

```txt
user:1과 user:2 저장 후 = 20바이트  
GET user:1 실행          = user:1이 가장 최근 사용 Key가 됨  
user:3 저장 후 임시 합계 = 33바이트  
maxmemory               = 30바이트  
가장 오래된 user:2 제거  = 33 - 9 = 24바이트  
```

이 프로젝트는 요구사항에 따라 전체 사용량이 초과되는 일반적인 경우에는 `SET`을 완료한 뒤 LRU를 제거한다. 그러나 단일 엔트리 하나가 제한보다 큰 경우에는 저장하지 않고 OOM을 반환한다.  

### 🟡 TTL (Time To Live)  

TTL은 Time To Live의 줄임말이며, Key가 살아 있을 수 있는 남은 시간을 뜻한다.  

```txt
mini-redis> SET token abc  
OK  
mini-redis> TTL token  
(integer) -1  
mini-redis> EXPIRE token 3  
(integer) 1  
mini-redis> TTL token  
(integer) 2  
```

`TTL token`의 양수 결과는 명령을 입력하는 데 걸린 시간에 따라 `0`, `1`, `2` 중 하나가 될 수 있다.  

3초가 지난 뒤 다시 조회한다.  

```txt
mini-redis> GET token  
(nil)  
mini-redis> TTL token  
(integer) -2  
```

TTL 결과의 의미는 다음과 같다.  

| 결과 | 의미 |  
| --- | --- |
| 양수 또는 `0` | 만료까지 남은 초다. |  
| `-1` | Key는 존재하지만 TTL이 없다. |  
| `-2` | Key가 없거나 이미 만료됐다. |  

`EXPIRE`에 `0` 이하를 전달하면 해당 Key를 즉시 만료시킨다.  

```txt
mini-redis> SET temp value  
OK  
mini-redis> EXPIRE temp 0  
(integer) 1  
mini-redis> GET temp  
(nil)  
```


<br><br>

## 🟢 에러 출력 확인하기  

### 🟡 존재하지 않는 명령어  

```txt
mini-redis> HELLO  
(error) ERR unknown command 'HELLO'  
```

### 🟡 필요한 인자가 없는 명령어  

```txt
mini-redis> GET  
(error) ERR wrong number of arguments for 'GET' command  
```

### 🟡 숫자가 아닌 maxmemory  

```txt
mini-redis> CONFIG SET maxmemory abc  
(error) ERR value is not an integer or out of range  
```

### 🟡 닫히지 않은 큰따옴표  

```txt
mini-redis> SET name "Alice  
(error) ERR syntax error  
```



<br><br>

## 🟢 도대체 원리가 무엇일까?  

### 🟡 한 개의 데이터가 저장되는 실제 구조  

```txt
Hash Map 버킷의 연결 리스트 노드  
    ↓ data  
HashEntry(key, value=lru_node)  
    ↓ value  
LRU 이중 연결 리스트의 Node  
    ↓ data  
Entry(key, value, expire_at)  
```

Hash Map에 실제 문자열 Value를 직접 복사해서 저장하지 않는다. Hash Map은 Key로 LRU 노드를 빠르게 찾을 수 있도록 `key → lru_node` 관계를 저장한다.  

실제 문자열 Value와 TTL은 LRU 노드 안의 `Entry`에 들어 있다.  

### 🟡 세 자료구조의 역할  

| 자료구조 | 담당 역할 | 사용하는 파일 |  
| --- | --- | --- |
| Hash Map | Key로 LRU 노드를 평균 `O(1)`에 찾는다. 충돌은 연결 리스트 체이닝으로 해결한다. | `mini_redis/hash_map.py` |  
| 이중 연결 리스트 | 최근 사용 Key는 Head, 가장 오래된 Key는 Tail에 둔다. | `mini_redis/doubly_linked_list.py` |  
| 최소 힙 | 가장 빠르게 만료될 `(expire_at, key)`를 루트에서 확인한다. | `mini_redis/min_heap.py` |  

![Mini Redis 목표 자료구조](public/images/mini_redis_target_architecture.png)  

### 🟡 SET 실행 흐름  

```txt
SET key value  
    ↓  
만료된 Key 먼저 정리  
    ↓  
Key와 Value의 UTF-8 바이트 계산  
    ↓  
단일 엔트리가 maxmemory보다 크면 저장하지 않고 OOM  
    ↓  
기존 Key면 같은 Entry를 덮어쓰고 TTL 제거  
새 Key면 Entry와 LRU 노드를 만들고 Hash Map에 연결  
    ↓  
LRU Head로 이동  
    ↓  
전체 메모리가 제한을 초과하면 LRU Tail부터 제거  
```

### 🟡 GET 실행 흐름  

```txt
GET key  
    ↓  
만료된 Key 먼저 정리  
    ↓  
Hash Map에서 Key로 LRU 노드를 찾음  
    ↓  
없으면 (nil)  
    ↓  
있으면 같은 노드를 LRU Head로 이동  
    ↓  
Node 안 Entry의 Value 반환  
```

### 🟡 TTL 만료 흐름  

```txt
EXPIRE key seconds  
    ↓  
Entry.expire_at에 실제 만료 시각 저장  
    ↓  
Min Heap에 (expire_at, key) 추가  
    ↓  
다음 명령 실행 시 purge_expired 호출  
    ↓  
힙 루트의 만료 시각이 현재 시각보다 작거나 같으면 pop  
    ↓  
현재 Entry의 만료 시각과 일치하면 데이터와 LRU 노드 삭제  
```

만료 시각이 됐을 때 별도의 백그라운드 스레드가 즉시 삭제하는 방식은 아니다. 다음 명령어가 실행될 때 만료된 Key를 정리하는 지연 삭제 방식이다.  

<br><br>

## 🟢 시간복잡도  

아래 시간복잡도는 Hash Map 충돌이 고르게 분산된 평균적인 경우를 기준으로 한다.  

| 명령어 또는 동작 | 평균 시간복잡도 | 이유 |  
| --- | --- | --- |
| `SET` | `O(1)` | Hash Map 저장과 LRU Head 삽입이 평균 상수 시간이다. Hash Map 확장이나 여러 Key 제거가 발생하면 더 오래 걸린다. |  
| `GET` | `O(1)` | Hash Map 조회와 기존 LRU 노드의 Head 이동이 평균 상수 시간이다. |  
| `DEL` | `O(1)` | Hash Map과 주소를 알고 있는 LRU 노드를 직접 제거한다. |  
| `EXISTS` | `O(1)` | Hash Map에서 Key를 조회한다. |  
| `DBSIZE` | `O(1)` | Hash Map이 관리하는 현재 크기를 반환한다. |  
| `KEYS` | `O(n)` | 저장된 모든 Key를 한 번씩 확인한다. |  
| `INFO memory` | `O(1)` | 미리 관리 중인 세 숫자를 반환한다. |  
| `CONFIG SET maxmemory` | 제거가 없다면 `O(1)` | 제한을 줄여 여러 Key가 제거되면 제거 개수만큼 반복한다. |  
| `EXPIRE` | `O(log n)` | 최소 힙에 만료 정보를 추가하고 위로 정렬한다. 여기서 `n`은 TTL 힙 항목 수다. |  
| `TTL` | 평균 `O(1)` | Hash Map에서 Entry를 찾아 만료 시각과 현재 시각을 계산한다. |  
| 만료 Key 한 개 정리 | `O(log n)` | 최소 힙 루트를 꺼낸 뒤 아래로 정렬한다. |  
| LRU 한 개 제거 | 평균 `O(1)` | Tail 노드와 Hash Map 엔트리를 직접 제거한다. |  

모든 공개 명령어는 실행 전에 만료 Key를 정리한다. 따라서 이미 만료된 TTL 항목이 여러 개 쌓여 있으면 해당 명령의 실제 실행 시간에는 만료 정리 비용도 포함된다.  






<br><br>

## 🟢 현재 구현 범위와 주의사항  

- 실제 Redis 네트워크 프로토콜과 TCP 서버는 구현하지 않았다.  
- 지원하는 데이터 타입은 String뿐이다.  
- 프로그램을 종료하면 메모리에 있던 데이터는 모두 사라진다.  
- 파일 저장, RDB(Redis Database), AOF(Append Only File)는 구현하지 않았다.  
- 여러 클라이언트의 동시 접속과 동시성 제어는 구현하지 않았다.  
- `KEYS`의 패턴 매칭과 정렬은 구현하지 않았다.  
- `maxmemory`는 실제 Python 프로세스 메모리가 아니라 Key와 Value의 UTF-8 바이트 합계다.  
- TTL 만료는 백그라운드 작업이 아니라 다음 명령 실행 시 정리한다.  
- Python 내장 `dict`와 `set`으로 핵심 저장 구조를 대체하지 않는다.  
- 보너스 과제인 Dynamic Array는 사용하지 않으며, Hash Map의 바깥 버킷 저장소와 Min Heap 내부 저장소에는 Python `list`를 사용한다.  

<br><br>

## 🟢 학습 완료 확인  

- Hash Map이 Key를 통해 실제 LRU 노드를 찾는 과정을 설명할 수 있다.  
- Hash Map 충돌이 체이닝 연결 리스트로 해결되는 과정을 설명할 수 있다.  
- GET과 SET이 LRU 노드를 Head로 옮기는 이유를 설명할 수 있다.  
- 메모리를 초과했을 때 Tail의 Key가 제거되는 이유를 설명할 수 있다.  
- OOM과 LRU 제거가 서로 다른 조건임을 설명할 수 있다.  
- 최소 힙의 `_heapify_up`과 `_heapify_down`을 설명할 수 있다.  
- TTL이 만료된 Key가 다음 명령 실행 시 삭제되는 과정을 설명할 수 있다.  
- `used_memory`를 UTF-8 바이트 기준으로 직접 계산할 수 있다.  
