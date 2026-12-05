import pandas as pd
import streamlit as st
from backend.halving import (
    COOLING_MULTIPLIERS,
    HARDWARE_PRESETS,
    MAX_SUPPLY_BTC,
    build_halving_schedule,
    estimate_miner_economics,
)


def render_halving_lab() -> None:
    st.subheader("Halving Schedule, 21M Supply & Hardware Economics")
    st.caption("Explore block reward halvings, asymptotic supply toward 21M BTC, and hardware/cooling presets.")

    col1, col2, col3 = st.columns(3)
    with col1:
        num_eras = st.slider("Halving Eras Shown", min_value=4, max_value=12, value=8)
    with col2:
        preset_name = st.selectbox("Hardware Preset", list(HARDWARE_PRESETS.keys()))
    with col3:
        cooling_mode = st.selectbox("Cooling Mode", list(COOLING_MULTIPLIERS.keys()))

    preset = HARDWARE_PRESETS[preset_name]
    st.info(
        f"**{preset.name}** — {preset.hashrate_th} TH/s | Base {preset.power_watts} W | "
        f"Control Board: *{preset.control_board}* | PDU: *{preset.pdu_spec}* | {preset.notes}"
    )

    schedule = build_halving_schedule(num_eras=num_eras)
    df = pd.DataFrame(schedule)

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.markdown("**Cumulative Supply vs. 21M Cap (BTC)**")
        st.line_chart(df.set_index("era")[["cumulative_supply_btc"]])
    with chart_col2:
        st.markdown("**Block Reward per Era (BTC)**")
        st.bar_chart(df.set_index("era")[["reward_btc"]])

    e1, e2, e3 = st.columns(3)
    with e1:
        tariff = st.number_input("Electricity Tariff (INR / kWh)", min_value=1.0, max_value=25.0, value=8.0, step=0.5)
    with e2:
        btc_price = st.number_input("Simulated BTC Price (INR)", min_value=500_000.0, max_value=50_000_000.0, value=7_500_000.0, step=100_000.0)
    with e3:
        era_idx = st.selectbox("Active Halving Era", options=df["era"].tolist(), index=min(4, len(df) - 1))

    active_reward = float(df.loc[df["era"] == era_idx, "reward_btc"].iloc[0])
    econ = estimate_miner_economics(
        preset_name=preset_name,
        cooling_mode=cooling_mode,
        electricity_rate_inr=tariff,
        btc_price_inr=btc_price,
        reward_btc=active_reward,
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Effective Power", f"{econ['effective_watts']} W")
    m2.metric("Daily Power Cost", f"₹{econ['daily_power_cost_inr']:,.2f}")
    m3.metric("Expected Daily BTC", f"{econ['daily_btc_expected']:.8f}")
    m4.metric("Est. Daily Net (INR)", f"₹{econ['daily_net_inr']:,.2f}")

    st.caption(f"Hard supply cap: {MAX_SUPPLY_BTC:,.0f} BTC. Every 210,000 blocks cuts the block subsidy in half.")
    st.dataframe(df, use_container_width=True)
