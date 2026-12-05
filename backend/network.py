import copy
from dataclasses import dataclass
from typing import Dict, List
from backend.blockchain import BlockchainSimulator


@dataclass
class NetworkNode:
    node_id: str
    label: str
    region: str
    simulator: BlockchainSimulator
    status: str = "Synced"


class P2PNetworkSimulator:
    """Simulates Packet Tracer-style multi-node propagation & longest-chain consensus."""

    def __init__(self, base_sim: BlockchainSimulator) -> None:
        self.nodes: Dict[str, NetworkNode] = {
            "node_mum": NetworkNode("node_mum", "Validator Alpha", "Mumbai", copy.deepcopy(base_sim)),
            "node_fra": NetworkNode("node_fra", "Miner Relay Beta", "Frankfurt", copy.deepcopy(base_sim)),
            "node_tyo": NetworkNode("node_tyo", "Observer Gamma", "Tokyo", copy.deepcopy(base_sim)),
        }

    def broadcast_from(self, source_node_id: str) -> List[str]:
        """Broadcasts source node's chain to peers; peers accept only if valid & >= their chain length."""
        logs: List[str] = []
        source = self.nodes[source_node_id]
        source_valid = all(s["valid"] for s in source.simulator.validate_chain())

        if not source_valid:
            source.status = "Rejected (Invalid Chain)"
            logs.append(f"{source.label} tried broadcasting a tampered/invalid chain — peers rejected it.")
            return logs

        source.status = "Synced (Source)"
        source_len = len(source.simulator.chain)

        for peer_id, peer in self.nodes.items():
            if peer_id == source_node_id:
                continue
            peer_valid = all(s["valid"] for s in peer.simulator.validate_chain())
            peer_len = len(peer.simulator.chain)

            if not peer_valid or source_len >= peer_len:
                peer.simulator = copy.deepcopy(source.simulator)
                peer.status = "Synced"
                logs.append(f"{peer.label} ({peer.region}) accepted chain from {source.label} (height {source_len - 1}).")
            else:
                peer.status = "Ahead (Kept Longer Chain)"
                logs.append(f"{peer.label} ({peer.region}) kept its own longer valid chain (height {peer_len - 1}).")

        return logs
