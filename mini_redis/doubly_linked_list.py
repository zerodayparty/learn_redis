class ListNode:  # 이중 연결 리스트의 노드 클래스다.
    def __init__(self, data):  # 노드 안에 저장할 데이터를 받는다.
        self.data = data  # 실제 데이터를 노드에 저장한다.
        self.prev = None  # 앞쪽 노드는 처음에 없다고 표시한다.
        self.next = None  # 뒤쪽 노드는 처음에 없다고 표시한다.


class DoublyLinkedList:  # 앞뒤로 이동 가능한 연결 리스트 클래스다.
    def __init__(self):  # 빈 연결 리스트를 만든다.
        self.head = None  # 맨 앞 노드는 아직 없다고 표시한다.
        self.tail = None  # 맨 뒤 노드는 아직 없다고 표시한다.
        self._size = 0  # 들어 있는 노드 개수를 0으로 시작한다.

    def size(self):  # 노드 개수를 알려준다.
        return self._size  # 현재 노드 개수를 반환한다.

    def insert_front(self, data):       # 데이터를 맨 앞에 넣는다.
        node = ListNode(data)           # 새 데이터를 담은 노드를 만든다.
        node.next = self.head           # 새 노드 뒤를 기존 head로 연결한다.
        
        if self.head is not None:       # 기존 head가 있으면 앞 연결을 바꿔야 한다.
            self.head.prev = node       # 기존 head의 앞을 새 노드로 연결한다.
        self.head = node                # 새 노드를 head로 바꾼다.
        
        if self.tail is None:           # 리스트가 비어 있었다면 tail도 비어 있다.
            self.tail = node            # 새 노드를 tail로도 설정한다.
        self._size = self._size + 1     # 노드 개수를 1 늘린다.
        return node                     # 나중에 빠르게 삭제할 수 있게 노드를 반환한다.

    def insert_back(self, data):        # 데이터를 맨 뒤에 넣는다.
        node = ListNode(data)           # 새 데이터를 담은 노드를 만든다.
        node.prev = self.tail           # 새 노드 앞을 기존 tail로 연결한다.

        if self.tail is not None:       # 기존 tail이 있으면 뒤 연결을 바꿔야 한다.
            self.tail.next = node       # 기존 tail의 뒤를 새 노드로 연결한다.
        self.tail = node                # 새 노드를 tail로 바꾼다.
        
        if self.head is None:           # 리스트가 비어 있었다면 head도 비어 있다.
            self.head = node            # 새 노드를 head로도 설정한다.
        self._size = self._size + 1     # 노드 개수를 1 늘린다.
        
        return node                     # 나중에 빠르게 삭제할 수 있게 노드를 반환한다.

    def remove_front(self):  # 맨 앞 노드를 삭제한다.
        if self.head is None:  # 삭제할 head가 없으면 빈 리스트다.
            return None  # 삭제할 값이 없으니 None을 반환한다.
        return self.remove_node(self.head)  # head 노드를 일반 삭제 함수로 삭제한다.

    def remove_back(self):  # 맨 뒤 노드를 삭제한다.
        if self.tail is None:  # 삭제할 tail이 없으면 빈 리스트다.
            return None  # 삭제할 값이 없으니 None을 반환한다.
        return self.remove_node(self.tail)  # tail 노드를 일반 삭제 함수로 삭제한다.

    def remove_node(self, node):  # 이미 알고 있는 노드를 O(1)로 삭제한다.
        if node is None:  # 노드가 없으면 삭제할 수 없다.
            return None  # 삭제할 값이 없으니 None을 반환한다.
        if node.prev is not None:  # 앞 노드가 있으면 앞 노드의 뒤 연결을 바꾼다.
            node.prev.next = node.next  # 앞 노드가 삭제 노드 다음을 가리키게 한다.
        else:  # 앞 노드가 없으면 삭제 노드가 head다.
            self.head = node.next  # head를 다음 노드로 바꾼다.
        if node.next is not None:  # 뒤 노드가 있으면 뒤 노드의 앞 연결을 바꾼다.
            node.next.prev = node.prev  # 뒤 노드가 삭제 노드 앞을 가리키게 한다.
        else:  # 뒤 노드가 없으면 삭제 노드가 tail이다.
            self.tail = node.prev  # tail을 이전 노드로 바꾼다.
        node.prev = None  # 삭제된 노드의 앞 연결을 끊는다.
        node.next = None  # 삭제된 노드의 뒤 연결을 끊는다.
        self._size = self._size - 1  # 노드 개수를 1 줄인다.
        return node.data  # 삭제된 노드가 갖고 있던 데이터를 반환한다.

    def move_to_front(self, node):  # 기존 노드를 맨 앞으로 이동한다.
        if node is None:  # 이동할 노드가 없으면 할 일이 없다.
            return None  # 이동 결과가 없으니 None을 반환한다.
        if node is self.head:  # 이미 맨 앞이면 이동할 필요가 없다.
            return node  # 그대로 같은 노드를 반환한다.
        node.prev.next = node.next  # 앞 노드가 이동할 노드의 다음 노드를 가리키게 한다.
        if node.next is not None:  # 이동할 노드 뒤에 다른 노드가 있는지 확인한다.
            node.next.prev = node.prev  # 뒤 노드가 이동할 노드의 앞 노드를 가리키게 한다.
        else:  # 뒤 노드가 없으면 이동할 노드가 현재 tail이다.
            self.tail = node.prev  # tail을 이동할 노드의 앞 노드로 바꾼다.
        node.prev = None  # Head로 갈 노드 앞에는 아무 노드도 없게 만든다.
        node.next = self.head  # 이동할 노드 뒤를 기존 head와 연결한다.
        self.head.prev = node  # 기존 head 앞을 이동할 노드와 연결한다.
        self.head = node  # 기존 노드 객체를 새로운 head로 지정한다.
        return node  # 주소가 바뀌지 않은 같은 노드를 반환한다.
