import time
from ast import Tuple
from dataclasses import dataclass, field
from typing import Dict, List, NamedTuple, Optional

from app.datastore.entry_value import BaseValue, ValueType
from app.utils import now_ms


class StreamID(NamedTuple):
    ms: str
    seq: str

    def __str__(self):
        return f"{self.ms}-{self.seq}"


class StreamEntry(NamedTuple):
    id: StreamID
    fields: dict


class Pack(NamedTuple):
    size_entries: int
    size_bytes: int
    encoded: bytes
    index: list[StreamID]


class StreamIdSerializer:
    def __init__(self):
        pass

    def serialize(self, stream_id: StreamID) -> bytes:
        return int(stream_id.ms).to_bytes(8, "big") + int(stream_id.seq).to_bytes(
            8, "big"
        )

    def deserialize(self, data: bytes) -> StreamID:
        return StreamID(
            str(int.from_bytes(data[:8], "big")), str(int.from_bytes(data[8:], "big"))
        )


@dataclass
class RadixNode:
    # Each edge label is an arbitrary byte-string (compressed edge)
    children: dict[bytes, "RadixNode"] = field(default_factory=dict)
    # Our “pack”: entries stored at this node (very simple list for now)
    pack: list[tuple[StreamID, dict]] = field(default_factory=list)


class RadixTree:
    """
    Minimal compressed trie (radix tree) keyed by bytes.
    - insert(key_bytes, (id, fields)) appends to the landing node's pack.
    - Splitting logic is only for edges; we do NOT split packs yet (keep it basic).
    """

    def __init__(self) -> None:
        self.root = RadixNode()

    def insert(self, key: bytes, entry: tuple[StreamID, dict]) -> None:
        node = self.root
        s = key
        while True:
            edge, child, common = self._find_edge_with_common_prefix(node, s)
            if edge is None:
                # No matching prefix among children: add a new edge directly to a fresh node
                new_child = RadixNode()
                new_child.pack.append(entry)
                node.children[s] = new_child
                return

            if common == len(edge) == len(s):
                # exact edge match
                child.pack.append(entry)
                return

            if common == len(edge) < len(s):
                # existing edge fully matches a prefix of 's': descend
                node = child
                s = s[common:]
                continue

            # We need to split the existing edge
            # Case A: s is a prefix of edge => split edge and land entry at the new mid node
            if common == len(s) < len(edge):
                self._split_edge_prefix(node, edge, common)
                mid = node.children[edge[:common]]
                mid.pack.append(entry)
                return

            # Case B: split in the middle (divergence)
            self._split_edge_middle(node, edge, common)
            mid = node.children[edge[:common]]
            rem = s[common:]
            # Add a new child under 'mid' for the remainder of 's'
            new_child = RadixNode()
            new_child.pack.append(entry)
            mid.children[rem] = new_child
            return

    # -------- internal: edge ops --------

    def _find_edge_with_common_prefix(
        self, node: RadixNode, s: bytes
    ) -> tuple[Optional[bytes], Optional[RadixNode], int]:
        for edge, child in node.children.items():
            common = _common_prefix_len(edge, s)
            if common > 0:
                return edge, child, common
        return None, None, 0

    def _split_edge_prefix(self, node: RadixNode, edge: bytes, split_at: int) -> None:
        """
        s is a prefix of 'edge'. Create an intermediate node with label=edge[:split_at].
        """
        child = node.children.pop(edge)
        mid_label = edge[:split_at]
        tail_label = edge[split_at:]
        mid = RadixNode()
        mid.children[tail_label] = child
        node.children[mid_label] = mid

    def _split_edge_middle(self, node: RadixNode, edge: bytes, split_at: int) -> None:
        """
        Split existing edge into mid + two branches: keep old tail under mid.
        """
        child = node.children.pop(edge)
        mid_label = edge[:split_at]
        tail_label = edge[split_at:]
        mid = RadixNode()
        mid.children[tail_label] = child
        node.children[mid_label] = mid


def _common_prefix_len(a: bytes, b: bytes) -> int:
    m = min(len(a), len(b))
    i = 0
    while i < m and a[i] == b[i]:
        i += 1
    return i


class StreamIdGenerator:
    def __init__(self):
        self.last_id: Optional[StreamID] = None

    def get_next_id(self, ms: str, seq: str) -> tuple[StreamID, str]:
        # validate
        is_valid, error_message = self._validate_stream_id(StreamID(ms, seq))
        if not is_valid:
            return None, error_message
        self.last_id = self._find_next_id(ms, seq)
        return self.last_id, None

    def _find_next_id(self, ms: str, seq: str) -> StreamID:
        # Is first element
        # NO partials
        if not self.last_id and ms != "*" and seq != "*":
            return StreamID(ms, seq)
        # Full partials
        if not self.last_id and ms == "*" and seq == "*":
            return StreamID(str(self._get_now_ms()), "0")
        # Sequence partial
        if not self.last_id and ms != "*" and seq == "*":
            seq = "0" if ms != "0" else "1"
            return StreamID(ms, seq)

        # Is not first element
        # No partials
        if self.last_id and ms != "*" and seq != "*":
            return StreamID(ms, seq)
        # Full partials
        # When last id is less than now ms
        if (
            self.last_id
            and ms == "*"
            and seq == "*"
            and int(self.last_id.ms) < self._get_now_ms()
        ):
            return StreamID(str(self._get_now_ms()), "0")
        # When last id is equal to now ms
        if (
            self.last_id
            and ms == "*"
            and seq == "*"
            and int(self.last_id.ms) == self._get_now_ms()
        ):
            return StreamID(str(self.last_id.ms), str(int(self.last_id.seq) + 1))
        # Partial Sequence
        # When last id is less than ms
        if self.last_id and ms != "*" and seq == "*" and int(self.last_id.ms) < int(ms):
            seq = "0" if ms != "0" else "1"
            return StreamID(ms, seq)
        # When last id is equal to  ms
        if (
            self.last_id
            and ms != "*"
            and seq == "*"
            and int(self.last_id.ms) == int(ms)
        ):
            return StreamID(ms, str(int(self.last_id.seq) + 1))

    def _validate_stream_id(self, stream_id: StreamID) -> tuple[bool, str]:
        default_error_message = "ERR The ID specified in XADD is equal or smaller than the target stream top item"
        empty_error_message = "ERR The ID specified in XADD must be greater than 0-0"

        if stream_id.ms == "0" and stream_id.seq == "0":
            return False, empty_error_message

        if (
            self.last_id
            and stream_id.ms != "*"
            and int(stream_id.ms) < int(self.last_id.ms)
        ):
            return False, default_error_message
        elif (
            self.last_id
            and stream_id.seq != "*"
            and int(stream_id.seq) <= int(self.last_id.seq)
            and int(stream_id.ms) == int(self.last_id.ms)
        ):
            return False, default_error_message

        return True, ""

    def get_last_id(self) -> StreamID:
        return self.last_id

    @staticmethod
    def _get_now_ms() -> int:
        return int(time.time() * 1000)


class Stream(BaseValue):
    def __init__(self):
        super().__init__(None, ValueType.STREAM)
        self._tree = RadixTree()
        self._last_id: Optional[StreamID] = None
        self._length: int = 0
        self.stream_id_generator = StreamIdGenerator()
        self.stream_id_serializer = StreamIdSerializer()

    @property
    def last_id(self) -> StreamID:
        return self._last_id

    def xadd(
        self, fields: dict, input_stream_id: Optional[StreamID] = None
    ) -> tuple[StreamID, Optional[str]]:
        ms, seq = input_stream_id if input_stream_id else ("*", "*")
        stream_id, error_message = self.stream_id_generator.get_next_id(ms, seq)
        if not stream_id:
            return None, error_message
        # now insert into radix tree
        key = self.stream_id_serializer.serialize(stream_id)
        self._tree.insert(key, fields)
        self._length += 1
        return stream_id, None

    def xlen(self) -> int:
        return self._length

    def xrange(self, start: StreamID, end: StreamID) -> list[StreamEntry]:
        pass

    def validate_stream_id(self, stream_id: StreamID) -> tuple[bool, str]:
        default_error_message = "ERR The ID specified in XADD is equal or smaller than the target stream top item"
        empty_error_message = "ERR The ID specified in XADD must be greater than 0-0"

        if stream_id.ms == "0" and stream_id.seq == "0" and self._last_id is None:
            return False, empty_error_message

        if (
            self._last_id
            and stream_id.ms != "*"
            and int(stream_id.ms) < int(self._last_id.ms)
        ):
            return False, default_error_message
        elif (
            self._last_id
            and stream_id.seq != "*"
            and int(stream_id.seq) <= int(self._last_id.seq)
            and int(stream_id.ms) == int(self._last_id.ms)
        ):
            return False, default_error_message

        return True, ""

    def _get_next_id(self) -> StreamID:
        now = self._get_now_ms()
        if self._last_id is None:
            return StreamID(now, "0")
        if now > self._last_id.ms:
            return StreamID(now, "0")
        else:
            return StreamID(self._last_id.ms, str(int(self._last_id.seq) + 1))

    def determine_stream_id(self, stream_id: StreamID = None) -> StreamID:
        is_valid, error_message = self.validate_stream_id(stream_id)
        if not is_valid:
            return None, error_message
        if stream_id is None:
            return self._get_next_id(), None
        # is first element
        if not self._last_id:
            if stream_id.ms == "*":
                return self._get_next_id(), None
            elif stream_id.seq == "*":
                return StreamID(stream_id.ms, "1"), None
        else:
            # not first element
            if stream_id.ms == "*":
                return self._get_next_id(), None
            elif stream_id.seq == "*":
                ms = (
                    stream_id.ms
                    if int(stream_id.ms) > int(self._last_id.ms)
                    else self._last_id.ms
                )
                last_id_seq = int(self._last_id.seq)
                return StreamID(ms, str(last_id_seq + 1)), None
