import shlex  # 따옴표가 있는 명령어 문자열을 안전하게 나누기 위해 가져온다.

from mini_redis.engine import MiniRedisEngine  # 실제 데이터 처리 엔진 클래스를 가져온다.


class MiniRedis:  # CLI 명령어 문자열을 실행하는 Mini Redis 클래스다.
    def __init__(self, time_func=None):  # 저장소와 함께 Mini Redis 실행기를 만든다.
        self._store = MiniRedisEngine(time_func)  # 실제 데이터는 Engine이 관리하게 한다.

    def execute(self, line):  # 사용자 입력 한 줄을 실행하고 출력 문자열을 만든다.
        
        text = line.strip()  # 앞뒤 공백을 제거한다.

        if text == "":  # 빈 줄이면 실행할 명령이 없다.
            return ""  # 아무 출력도 하지 않는다.
        try:  # 따옴표 파싱은 실패할 수 있으므로 안전하게 감싼다.
            parts = shlex.split(text)  # 공백 기준으로 나누되 따옴표 안 공백은 유지한다.
        except ValueError:  # 따옴표가 닫히지 않는 등 문법이 잘못된 경우다.
            return "(error) ERR syntax error"  # 문법 에러를 Redis 스타일로 반환한다.
        if len(parts) == 0:  # 파싱 결과가 비어 있으면 실행할 명령이 없다.
            return ""  # 아무 출력도 하지 않는다.
        
        command = parts[0].upper()  # 명령어는 대소문자 구분 없이 처리하기 위해 대문자로 바꾼다.
        
        if command == "SET":  # SET 명령인지 확인한다.
            return self._execute_set(parts)  # SET 전용 처리 함수로 넘긴다.
        if command == "GET":  # GET 명령인지 확인한다.
            return self._execute_get(parts)  # GET 전용 처리 함수로 넘긴다.
        if command == "DEL":  # DEL 명령인지 확인한다.
            return self._execute_del(parts)  # DEL 전용 처리 함수로 넘긴다.
        if command == "EXISTS":  # EXISTS 명령인지 확인한다.
            return self._execute_exists(parts)  # EXISTS 전용 처리 함수로 넘긴다.
        if command == "DBSIZE":  # DBSIZE 명령인지 확인한다.
            return self._execute_dbsize(parts)  # DBSIZE 전용 처리 함수로 넘긴다.
        if command == "KEYS":  # KEYS 명령인지 확인한다.
            return self._execute_keys(parts)  # KEYS 전용 처리 함수로 넘긴다.
        if command == "CONFIG":  # CONFIG 명령인지 확인한다.
            return self._execute_config(parts)  # CONFIG 전용 처리 함수로 넘긴다.
        if command == "INFO":  # INFO 명령인지 확인한다.
            return self._execute_info(parts)  # INFO 전용 처리 함수로 넘긴다.
        if command == "EXPIRE":  # EXPIRE 명령인지 확인한다.
            return self._execute_expire(parts)  # EXPIRE 전용 처리 함수로 넘긴다.
        if command == "TTL":  # TTL 명령인지 확인한다.
            return self._execute_ttl(parts)  # TTL 전용 처리 함수로 넘긴다.
        
        return "(error) ERR unknown command '" + parts[0] + "'"  # 모르는 명령어 에러를 반환한다.

    def _execute_set(self, parts):  # SET key value 명령을 처리한다.
        if len(parts) != 3:  # SET은 명령어, 키, 값 총 3개 토큰이어야 한다.
            return self._wrong_args("SET")  # 인자 개수 오류를 반환한다.
        
        result = self._store.set_value(parts[1], parts[2])  # 저장소에 키와 값을 저장한다.
        
        if result == "OOM":  # 저장소가 메모리 초과를 알려준 경우다.
            return "(error) OOM command not allowed when used_memory > 'maxmemory'"  # OOM 에러를 반환한다.
        
        return "OK"  # SET 성공 결과를 반환한다.

    def _execute_get(self, parts):  # GET key 명령을 처리한다.
        if len(parts) != 2:  # GET은 명령어와 키 총 2개 토큰이어야 한다.
            return self._wrong_args("GET")  # 인자 개수 오류를 반환한다.
        value = self._store.get_value(parts[1])  # 저장소에서 값을 조회한다.
        if value is None:  # 값이 없으면 Redis의 nil이다.
            return "(nil)"  # nil 출력 문자열을 반환한다.
        return '"' + value + '"'  # 값이 있으면 큰따옴표로 감싸서 반환한다.

    def _execute_del(self, parts):  # DEL key 명령을 처리한다.
        if len(parts) != 2:  # DEL은 명령어와 키 총 2개 토큰이어야 한다.
            return self._wrong_args("DEL")  # 인자 개수 오류를 반환한다.
        return self._integer(self._store.delete_key(parts[1]))  # 삭제 결과 정수를 Redis 스타일로 반환한다.

    def _execute_exists(self, parts):  # EXISTS key 명령을 처리한다.
        if len(parts) != 2:  # EXISTS는 명령어와 키 총 2개 토큰이어야 한다.
            return self._wrong_args("EXISTS")  # 인자 개수 오류를 반환한다.
        return self._integer(self._store.exists(parts[1]))  # 존재 여부 정수를 Redis 스타일로 반환한다.

    def _execute_dbsize(self, parts):  # DBSIZE 명령을 처리한다.
        if len(parts) != 1:  # DBSIZE는 추가 인자가 없어야 한다.
            return self._wrong_args("DBSIZE")  # 인자 개수 오류를 반환한다.
        return self._integer(self._store.dbsize())  # 저장된 키 개수를 Redis 스타일로 반환한다.

    def _execute_keys(self, parts):  # KEYS 명령을 처리한다.
        if len(parts) != 1:  # KEYS는 패턴 인자를 구현하지 않으므로 추가 인자가 없어야 한다.
            return self._wrong_args("KEYS")  # 인자 개수 오류를 반환한다.
        keys = self._store.keys()  # 저장소에서 키 list를 가져온다. (Python list다)
        if len(keys) == 0:  # len()으로 list의 길이를 확인한다. 키가 하나도 없으면 빈 배열다.
            return "(empty array)"  # 빈 배열 출력 문자열을 반환한다.
        lines = []  # 여러 줄 출력을 만들기 위한 임시 list다.
        index = 0  # 0번 키부터 출력 문자열을 만들다.
        while index < len(keys):  # 모든 키를 한 줄씩 처리한다.
            lines.append(str(index + 1) + '. "' + keys[index] + '"')  # keys[index]로 list에 직접 접근한다.
            index = index + 1  # 다음 키로 이동한다.
        return "\n".join(lines)  # 여러 줄을 줄바꿼 문자로 합쳐 반환한다.

    def _execute_config(self, parts):  # CONFIG SET maxmemory bytes 명령을 처리한다.
        if len(parts) != 4:  # CONFIG SET maxmemory는 총 4개 토큰이어야 한다.
            return self._wrong_args("CONFIG")  # 인자 개수 오류를 반환한다.
        if parts[1].upper() != "SET" or parts[2].lower() != "maxmemory":  # 지원하는 CONFIG 형태인지 확인한다.
            return "(error) ERR unknown command 'CONFIG'"  # 지원하지 않는 CONFIG 형태는 모르는 명령으로 처리한다.
        bytes_value = self._parse_non_negative_integer(parts[3])  # maxmemory 값을 0 이상의 정수로 파싱한다.
        if bytes_value is None:  # 정수 파싱에 실패한 경우다.
            return self._integer_error()  # 정수 에러를 반환한다.
        self._store.set_maxmemory(bytes_value)  # 저장소에 메모리 제한을 설정한다.
        return "OK"  # 설정 성공 결과를 반환한다.

    def _execute_info(self, parts):  # INFO memory 명령을 처리한다.
        if len(parts) != 2:  # INFO memory는 총 2개 토큰이어야 한다.
            return self._wrong_args("INFO")  # 인자 개수 오류를 반환한다.
        if parts[1].lower() != "memory":  # memory 외 INFO는 구현하지 않았다.
            return "(error) ERR unknown command 'INFO'"  # 지원하지 않는 INFO 형태는 모르는 명령으로 처리한다.
        used_memory, maxmemory, evicted_keys = self._store.info_memory()  # 저장소에서 메모리 정보를 가져온다.
        used_line = "used_memory:" + str(used_memory)  # 사용 중인 메모리 한 줄을 만든다.
        max_line = "maxmemory:" + str(maxmemory)  # 최대 메모리 한 줄을 만든다.
        evicted_line = "evicted_keys:" + str(evicted_keys)  # 제거된 Key 개수 한 줄을 만든다.
        return used_line + "\n" + max_line + "\n" + evicted_line  # 세 줄을 줄바꿈으로 연결해 반환한다.

    def _execute_expire(self, parts):  # EXPIRE key seconds 명령을 처리한다.
        if len(parts) != 3:  # EXPIRE는 명령어, 키, 초 총 3개 토큰이어야 한다.
            return self._wrong_args("EXPIRE")  # 인자 개수 오류를 반환한다.
        
        seconds = self._parse_integer(parts[2])  # seconds 값을 정수로 파싱한다.
        
        if seconds is None:  # 정수 파싱에 실패한 경우다.
            return self._integer_error()  # 정수 에러를 반환한다.
        
        return self._integer(self._store.expire(parts[1], seconds))  # TTL 설정 결과를 Redis 스타일 정수로 반환한다.

    def _execute_ttl(self, parts):  # TTL key 명령을 처리한다.
        if len(parts) != 2:  # TTL은 명령어와 키 총 2개 토큰이어야 한다.
            return self._wrong_args("TTL")  # 인자 개수 오류를 반환한다.
        return self._integer(self._store.ttl(parts[1]))  # TTL 조회 결과를 Redis 스타일 정수로 반환한다.

    def _parse_integer(self, text):  # 문자열을 정수로 바꾼다.
        try:  # int 변환은 실패할 수 있으므로 안전하게 감싼다.
            return int(text)  # 변환에 성공하면 정수를 반환한다.
        except ValueError:  # 숫자가 아닌 문자열이면 실패한다.
            return None  # 실패를 None으로 알려준다.

    def _parse_non_negative_integer(self, text):  # 문자열을 0 이상의 정수로 바꾼다.
        value = self._parse_integer(text)  # 먼저 일반 정수로 파싱한다.
        if value is None:  # 일반 정수 파싱에 실패했다면 그대로 실패다.
            return None  # 실패를 None으로 알려준다.
        if value < 0:  # 음수는 maxmemory 값으로 허용하지 않는다.
            return None  # 실패를 None으로 알려준다.
        return value  # 0 이상의 정수 값을 반환한다.

    def _integer(self, value):  # Redis 스타일 정수 출력 문자열을 만든다.
        return "(integer) " + str(value)  # 정수 앞에 (integer)를 붙여 반환한다.

    def _wrong_args(self, command):  # 인자 개수 오류 문자열을 만든다.
        return "(error) ERR wrong number of arguments for '" + command + "' command"  # Redis 스타일 인자 오류를 반환한다.

    def _integer_error(self):  # 정수 파싱 실패 오류 문자열을 만든다.
        return "(error) ERR value is not an integer or out of range"  # Redis 스타일 정수 오류를 반환한다.


def main():  # CLI 프로그램의 시작 함수다.
    redis = MiniRedis()  # Mini Redis 실행기를 만든다.
    
    while True:  # 사용자가 종료할 때까지 계속 입력을 받는다.
        try:  # 키보드 입력은 종료 신호가 올 수 있으므로 안전하게 감싼다.
            line = input("mini-redis> ")  # 프롬프트를 보여주고 한 줄을 입력받는다.

        except EOFError:  # Ctrl+D 같은 입력 종료가 들어온 경우다.
            print()  # 프롬프트 줄을 깔끔하게 끝낸다.
            return  # 프로그램을 종료한다.
        
        if line.strip().lower() in ("exit", "quit"):  # exit 또는 quit이면 종료한다.
            return  # 프로그램을 종료한다.

        output = redis.execute(line)  # 입력한 명령어를 실행한다.
        
        if output != "":  # 출력할 내용이 있을 때만 화면에 찍는다.
            print(output)  # 실행 결과를 출력한다.


if __name__ == "__main__":  # 이 파일을 직접 실행했는지 확인한다.
    main()  # 직접 실행된 경우 CLI를 시작한다.
