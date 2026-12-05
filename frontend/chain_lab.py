import streamlit as st
from backend.blockchain import BlockchainSimulator


def render_chain_lab(sim: BlockchainSimulator) -> None:
    st.subheader("Chain & Proof-of-Work Lab")
    st.caption("Simulate SHA-256 block linking, nonce mining, and tamper detection in a virtual sandbox.")

    top_l, top_r = st.columns([1.2, 2])
    with top_l:
        new_diff = st.slider("Target Difficulty (Leading Zeros)", min_value=1, max_value=4, value=sim.difficulty)
        sim.difficulty = new_diff

    with top_r:
        tx_data = st.text_input("New Block Payload / Transactions", placeholder="e.g., Alice -> Bob: 1.5 BTC")
        if st.button("Mine & Append Block", type="primary"):
            mined, attempts, ms = sim.add_block(tx_data)
            if mined:
                st.success(f"Block mined in {attempts:,} attempts ({ms:.1f} ms).")
            else:
                st.warning(f"Reached attempt cap ({attempts:,}) in {ms:.1f} ms.")

    statuses = sim.validate_chain()
    all_ok = all(item["valid"] for item in statuses)
    if all_ok:
        st.success("Chain Status: INTACT — Every block hash, PoW target, and previous_hash link is valid.")
    else:
        st.error("Chain Status: TAMPER DETECTED — One or more blocks or downstream links are broken.")

    for idx, block in enumerate(sim.chain):
        status = statuses[idx]
        card_cls = "block-valid" if status["valid"] else "block-broken"
        badge = "VALID" if status["valid"] else "INVALID / TAMPERED"

        st.markdown(f'<div class="block-card {card_cls}">', unsafe_allow_html=True)
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"**Block #{block.index}** — {badge}")
        with c2:
            if st.button(f"Re-Mine #{block.index}", key=f"remine_{block.index}"):
                mined, attempts, ms = sim.remine_block(block.index)
                st.info(f"Re-mined Block #{block.index} in {attempts:,} attempts ({ms:.1f} ms).")
                st.rerun()

        edited_data = st.text_input(
            "Block Data (edit to test tamper detection)",
            value=block.data,
            key=f"data_{block.index}",
        )
        if edited_data != block.data:
            sim.update_block_data(block.index, edited_data)
            st.rerun()

        st.markdown(f"**Nonce:** {block.nonce}")
        st.markdown(f'**Prev Hash:** <span class="hash-mono">{block.previous_hash}</span>', unsafe_allow_html=True)
        st.markdown(f'**Block Hash:** <span class="hash-mono">{block.hash}</span>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
