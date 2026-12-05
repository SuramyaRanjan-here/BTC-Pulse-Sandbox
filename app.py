import streamlit as st
from backend.blockchain import BlockchainSimulator
from frontend.chain_lab import render_chain_lab
from frontend.halving_lab import render_halving_lab
from frontend.styles import apply_theme

apply_theme()

if "sim" not in st.session_state:
    st.session_state.sim = BlockchainSimulator(difficulty=2)

sim: BlockchainSimulator = st.session_state.sim

st.title("BTCPulse")
st.markdown("Interactive **Proof-of-Work**, **Blockchain Integrity**, and **Halving Economics** Sandbox")

with st.sidebar:
    st.header("Sandbox Controls")
    st.download_button(
        label="Export Lab State (.JSON)",
        data=sim.to_json(),
        file_name="btcpulse_lab.json",
        mime="application/json",
    )
    uploaded_json = st.file_uploader("Import Lab State (.JSON)", type=["json"])
    if uploaded_json is not None:
        try:
            st.session_state.sim = BlockchainSimulator.from_json(uploaded_json.getvalue().decode("utf-8"))
            st.success("Loaded simulation state.")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not load JSON: {exc}")

    if st.button("Reset Chain"):
        st.session_state.sim = BlockchainSimulator(difficulty=sim.difficulty)
        st.rerun()

tab1, tab2 = st.tabs(["⛓️ Chain & PoW Lab", "📉 Halving & Hardware Economics"])
with tab1:
    render_chain_lab(sim)
with tab2:
    render_halving_lab()
