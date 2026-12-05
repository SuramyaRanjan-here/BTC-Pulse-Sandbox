import hashlib
import json
import time
from dataclasses import dataclass, asdict
from typing import List, Tuple


@dataclass
class Block:
    index: int
    timestamp: float
    data: str
    previous_hash: str
    nonce: int = 0
    hash: str = ""

    def __post_init__(self) -> None:
        if not self.hash:
            self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        payload = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "data": self.data,
                "previous_hash": self.previous_hash,
                "nonce": self.nonce,
            },
            sort_keys=True,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def mine(self, difficulty: int, max_attempts: int = 2_000_000) -> Tuple[bool, int, float]:
        target = "0" * max(1, min(difficulty, 6))
        start = time.perf_counter()
        attempts = 0
        self.nonce = 0

        while attempts < max_attempts:
            attempts += 1
            candidate = self.calculate_hash()
            if candidate.startswith(target):
                self.hash = candidate
                elapsed_ms = (time.perf_counter() - start) * 1000
                return True, attempts, elapsed_ms
            self.nonce += 1

        elapsed_ms = (time.perf_counter() - start) * 1000
        self.hash = self.calculate_hash()
        return False, attempts, elapsed_ms


class BlockchainSimulator:
    def __init__(self, difficulty: int = 2, blocks: List[Block] | None = None) -> None:
        self.difficulty = max(1, min(difficulty, 6))
        if blocks:
            self.chain = blocks
        else:
            genesis = Block(index=0, timestamp=time.time(), data="Genesis Block — BTCPulse Lab", previous_hash="0" * 64)
            genesis.mine(self.difficulty)
            self.chain = [genesis]

    def add_block(self, data: str) -> Tuple[bool, int, float]:
        prev_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            data=data.strip() or f"Tx Batch #{len(self.chain)}",
            previous_hash=prev_block.hash,
        )
        mined, attempts, elapsed_ms = new_block.mine(self.difficulty)
        self.chain.append(new_block)
        return mined, attempts, elapsed_ms

    def update_block_data(self, index: int, new_data: str) -> None:
        if 0 <= index < len(self.chain):
            self.chain[index].data = new_data

    def remine_block(self, index: int) -> Tuple[bool, int, float]:
        if not (0 <= index < len(self.chain)):
            return False, 0, 0.0
        block = self.chain[index]
        if index > 0:
            block.previous_hash = self.chain[index - 1].hash
        mined, attempts, elapsed_ms = block.mine(self.difficulty)
        # Re-link downstream blocks so their previous_hash points to the updated block
        for i in range(index + 1, len(self.chain)):
            self.chain[i].previous_hash = self.chain[i - 1].hash
            self.chain[i].hash = self.chain[i].calculate_hash()
        return mined, attempts, elapsed_ms

    def validate_chain(self) -> List[dict]:
        target = "0" * self.difficulty
        statuses = []
        for i, block in enumerate(self.chain):
            recomputed = block.calculate_hash()
            hash_ok = block.hash == recomputed
            pow_ok = block.hash.startswith(target)
            link_ok = True if i == 0 else (block.previous_hash == self.chain[i - 1].hash)
            statuses.append(
                {
                    "index": block.index,
                    "valid": hash_ok and pow_ok and link_ok,
                    "hash_ok": hash_ok,
                    "pow_ok": pow_ok,
                    "link_ok": link_ok,
                }
            )
        return statuses

    def to_json(self) -> str:
        return json.dumps(
            {
                "difficulty": self.difficulty,
                "chain": [asdict(b) for b in self.chain],
            },
            indent=2,
        )

    @classmethod
    def from_json(cls, raw_json: str) -> "BlockchainSimulator":
        payload = json.loads(raw_json)
        blocks = [Block(**item) for item in payload.get("chain", [])]
        return cls(difficulty=int(payload.get("difficulty", 2)), blocks=blocks if blocks else None)
