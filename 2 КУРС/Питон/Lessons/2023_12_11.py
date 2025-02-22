class ListNode:
    def __init__(self, value, _next = None):
        self.value = value
        self.next = _next

class MyList:
    def __init__(self,lst = []):
        self.head = None

        for item in reversed(lst):
            self.append_begin(item)

    def append_begin(self,value):
        self.head = ListNode(value,self.head)

    def __str__(self):
        items = []
        cur = self.head
        while cur is not None:
            items.append(str(cur.value))
            cur = cur.next
        return f"[{', '.join(items)}]"

    def __len__(self):
        k = 0
        cur = self.head
        while cur is not None:
            k += 1
            cur = cur.next
        return k
    def __contains__(self, item):
        cur = self.head
        while cur is not None:
            if cur.value == item:
                return True
            cur = cur.next
        return False

    def __iter__(self):
        items = []
        cur = self.head
        while cur is not None:
            items.append(cur.value)
            cur = cur.next
        return iter(items)

    def __index__(self,index):
        items = []
        cur = self.head
        while cur is not None:
            items.append(cur.value)
            cur = cur.next
        return items[index]






m = MyList([1,2,3])
print(m[1])