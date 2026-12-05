import json
import urllib.request
from dataclasses import dataclass
from typing import Dict, List


MAX_SUPPLY_BTC = 21_000_000.0
INITIAL_REWARD_BTC = 50.0
HALVING_INTERVAL_BLOCKS = 210_000


@dataclass(frozen=True)
class HardwarePreset:
    name: str
    hashrate_th: float
    power_watts: float
    cooling_type: str
    cooling_overhead_pct: float
    control_board: str
    pdu_spec: str
    notes: str


HARDWARE_PRESETS: Dict[str, HardwarePreset] = {
    "NerdMiner NerdQaxe++": HardwarePreset(
        name="NerdMiner NerdQaxe++",
        hashrate_th=4.8,
        power_watts=72.0,
        cooling_type="Air (Desktop Fan)",
        cooling_overhead_pct=0.0,
        control_board="ESP32-S3 + ASIC Controller",
        pdu_spec="Standard 12V DC / Wall Adapter",
        notes="Low-power desk solo/lottery miner (~40 dB) for SHA-256 learning.",
    ),
    "Canaan Avalon Q": HardwarePreset(
        name="Canaan Avalon Q",
        hashrate_th=90.0,
        power_watts=1674.0,
        cooling_type="Air (Quiet Home Chassis)",
        cooling_overhead_pct=0.0,
        control_board="Avalon Main Control Board",
        pdu_spec="110V-240V Home Circuit / Smart Plug",
        notes="Quiet home ASIC miner (~45-65 dB) with adjustable power modes.",
    ),
    "Hydro Rack Cluster (AMP-H200 Style)": HardwarePreset(
        name="Hydro Rack Cluster (AMP-H200 Style)",
        hashrate_th=4500.0,
        power_watts=75_000.0,
        cooling_type="Hydro Cooling (Water Manifold + Dry Cooler)",
        cooling_overhead_pct=4.5,
        control_board="Rack & Hashboard Controller Array",
        pdu_spec="3-Phase Smart Rack PDU",
        notes="Liquid-cooled rack setup with closed-loop coolant circulation.",
    ),
    "Immersion Tank Rig (C6 Style)": HardwarePreset(
        name="Immersion Tank Rig (C6 Style)",
        hashrate_th=1200.0,
        power_watts=21_000.0,
        cooling_type="Immersion Cooling (Dielectric Bath)",
        cooling_overhead_pct=6.0,
        control_board="Immersion-Ready ASIC Control Board",
        pdu_spec="High-Current Rack PDU (200-240V)",
        notes="Submerged dielectric bath reducing fan noise and enabling overclocking.",
    ),
}

COOLING_MULTIPLIERS: Dict[str, float] = {
    "Air-Cooled": 1.00,
    "Hydro Cooling": 1.045,
    "Immersion Cooling": 1.06,
}


def _fetch_json(url: str, timeout: float = 4.0):
    req = urllib.request.Request(url, headers={"User-Agent": "BTCPulse-Simulator/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_bitcoin_metrics() -> dict:
    """Fetches live BTC price (INR), block height, and network hashrate with safe fallback."""
    metrics = {
        "btc_price_inr": 7_900_000.0,
        "block_height": 930_000,
        "current_era": 4,
        "network_hashrate_eh": 750.0,
        "is_live": False,
    }
    try:
        price_data = _fetch_json("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=inr")
        inr_price = float(price_data["bitcoin"]["inr"])
        if inr_price > 0:
            metrics["btc_price_inr"] = inr_price
            metrics["is_live"] = True
    except Exception:
        pass

    try:
        height = int(_fetch_json("https://mempool.space/api/blocks/tip/height"))
        if height > 0:
            metrics["block_height"] = height
            metrics["current_era"] = height // HALVING_INTERVAL_BLOCKS
            metrics["is_live"] = True
    except Exception:
        pass

    try:
        hr_data = _fetch_json("https://mempool.space/api/v1/mining/hashrate/3d")
        current_hr_hs = float(hr_data.get("currentHashrate", 0))
        if current_hr_hs > 0:
            metrics["network_hashrate_eh"] = round(current_hr_hs / 1e18, 2)
            metrics["is_live"] = True
    except Exception:
        pass

    return metrics


def build_halving_schedule(
    num_eras: int = 8,
    halving_interval: int = HALVING_INTERVAL_BLOCKS,
    block_minutes: float = 10.0,
) -> List[dict]:
    schedule = []
    cumulative_btc = 0.0
    total_minutes = 0.0

    for era in range(num_eras):
        reward = INITIAL_REWARD_BTC / (2 ** era)
        era_btc = reward * halving_interval
        cumulative_btc = min(MAX_SUPPLY_BTC, cumulative_btc + era_btc)
        era_days = (halving_interval * block_minutes) / (60.0 * 24.0)
        total_minutes += halving_interval * block_minutes
        schedule.append(
            {
                "era": era,
                "start_block": era * halving_interval,
                "end_block": (era + 1) * halving_interval,
                "reward_btc": round(reward, 8),
                "era_supply_btc": round(era_btc, 2),
                "cumulative_supply_btc": round(cumulative_btc, 2),
                "supply_pct": round((cumulative_btc / MAX_SUPPLY_BTC) * 100.0, 2),
                "approx_years": round(total_minutes / (60.0 * 24.0 * 365.25), 1),
                "era_days": round(era_days, 1),
            }
        )
    return schedule


def estimate_miner_economics(
    preset_name: str,
    cooling_mode: str,
    electricity_rate_inr: float,
    btc_price_inr: float,
    network_hashrate_eh: float = 750.0,
    reward_btc: float = 3.125,
) -> dict:
    preset = HARDWARE_PRESETS[preset_name]
    cooling_mult = COOLING_MULTIPLIERS.get(cooling_mode, 1.0)
    effective_watts = preset.power_watts * cooling_mult
    daily_kwh = (effective_watts * 24.0) / 1000.0
    daily_power_cost_inr = daily_kwh * electricity_rate_inr

    network_th = max(network_hashrate_eh * 1_000_000.0, 1.0)
    daily_btc_expected = (preset.hashrate_th / network_th) * 144.0 * reward_btc
    daily_revenue_inr = daily_btc_expected * btc_price_inr
    daily_net_inr = daily_revenue_inr - daily_power_cost_inr

    return {
        "effective_watts": round(effective_watts, 1),
        "daily_kwh": round(daily_kwh, 2),
        "daily_power_cost_inr": round(daily_power_cost_inr, 2),
        "daily_btc_expected": daily_btc_expected,
        "daily_revenue_inr": round(daily_revenue_inr, 2),
        "daily_net_inr": round(daily_net_inr, 2),
    }
