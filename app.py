import csv
import io
import time

import pandas as pd
import streamlit as st
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Quantum Glow | Quantum Experiments",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# SESSION STATE
# ============================================================
DEFAULTS = {
    "page": "Home",
    "dice_history": [],
    "dice_latest": None,
    "dice_stats": None,
    "coin_history": [],
    "coin_latest": None,
    "coin_batch": [],
    "bit_history": [],
    "bit_latest": None,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, list) else value

# ============================================================
# THEME
# ============================================================
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #FFF8FC 0%, #F6ECFA 52%, #FCEEF5 100%);
        color: #493447;
    }
    h1 { color: #A34F83 !important; font-weight: 800 !important; }
    h2, h3 { color: #A45D8D !important; }
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #FFFFFF, #F8E5F1);
        border: 1px solid #E8C9DD;
        padding: 16px;
        border-radius: 16px;
        box-shadow: 0 4px 15px #EAD5E5;
    }
    div.stButton > button, div.stDownloadButton > button {
        background: linear-gradient(90deg, #C06C9B, #A78BFA);
        color: white;
        border: 0;
        border-radius: 13px;
        font-weight: 700;
        padding: 10px 14px;
        min-height: 44px;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        color: white;
        border: 0;
        background: linear-gradient(90deg, #A34F83, #8665D8);
    }
    [data-testid="stProgressBar"] > div > div { background-color: #C06C9B; }
    .hero {
        text-align: center;
        padding: 26px 12px 18px 12px;
        border: 1px solid #E8C9DD;
        border-radius: 22px;
        background: linear-gradient(120deg, #FFFFFFCC, #F8E5F1CC, #EEE6FC); 
        margin-bottom: 18px;
    }
    .hero h1 { font-size: 42px; margin-bottom: 4px; }
    .hero p { color: #80677D; font-size: 16px; }
    .experiment-card {
        background: linear-gradient(145deg, #FFFFFF, #F8EAF3);
        border: 1px solid #E8C9DD;
        border-radius: 18px;
        padding: 20px;
        min-height: 190px;
        box-shadow: 0 4px 14px #EAD5E5;
    }
    .experiment-card h3 { margin-top: 4px; }
    .soft-note {
        background: #F7EFFA;
        border-left: 4px solid #B47AA7;
        padding: 12px 15px;
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DICE_FACES = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}

# ============================================================
# QUANTUM FUNCTIONS
# ============================================================
@st.cache_resource
def get_simulator():
    return AerSimulator()


def run_quantum_circuit(circuit, shots=1, memory=False):
    simulator = get_simulator()
    compiled = transpile(circuit, simulator)
    return simulator.run(compiled, shots=shots, memory=memory).result()


def quantum_coin_flip():
    circuit = QuantumCircuit(1, 1)
    circuit.h(0)
    circuit.measure(0, 0)
    result = run_quantum_circuit(circuit, shots=1)
    bit = next(iter(result.get_counts())).replace(" ", "")
    return int(bit, 2)


def quantum_coin_batch(number_of_flips):
    circuit = QuantumCircuit(1, 1)
    circuit.h(0)
    circuit.measure(0, 0)
    result = run_quantum_circuit(circuit, shots=number_of_flips)
    counts = result.get_counts()
    return [int(bit.replace(" ", ""), 2) for bit, count in counts.items() for _ in range(count)]


def quantum_random_bits(number_of_bits):
    circuit = QuantumCircuit(number_of_bits, number_of_bits)
    circuit.h(range(number_of_bits))
    circuit.measure(range(number_of_bits), range(number_of_bits))
    result = run_quantum_circuit(circuit, shots=1)
    bit_string = next(iter(result.get_counts())).replace(" ", "")
    return bit_string


def quantum_dice():
    # Rejection sampling: 000 through 101 map uniformly to dice faces 1–6.
    # 110 and 111 are rejected, avoiding modulo bias.
    circuit = QuantumCircuit(3, 3)
    circuit.h([0, 1, 2])
    circuit.measure([0, 1, 2], [0, 1, 2])
    while True:
        result = run_quantum_circuit(circuit, shots=1)
        binary = next(iter(result.get_counts())).replace(" ", "")
        value = int(binary, 2)
        if value < 6:
            return value + 1


def generate_dice_statistics(target=1000):
    simulator = get_simulator()
    circuit = QuantumCircuit(3, 3)
    circuit.h([0, 1, 2])
    circuit.measure([0, 1, 2], [0, 1, 2])
    compiled = transpile(circuit, simulator)
    counts = {face: 0 for face in range(1, 7)}
    accepted = 0
    while accepted < target:
        result = simulator.run(compiled, shots=1500, memory=True).result()
        for binary in result.get_memory():
            value = int(binary.replace(" ", ""), 2)
            if value < 6:
                counts[value + 1] += 1
                accepted += 1
                if accepted >= target:
                    break
    return counts


def circuit_text(number_of_qubits=3):
    circuit = QuantumCircuit(number_of_qubits, number_of_qubits)
    circuit.h(range(number_of_qubits))
    circuit.measure(range(number_of_qubits), range(number_of_qubits))
    return circuit.draw(output="text")

# ============================================================
# NAVIGATION HELPERS
# ============================================================
def go_to(page):
    st.session_state.page = page


def page_header(emoji, title, subtitle):
    st.markdown(
        f"<div class='hero'><h1>{emoji} {title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================
with st.sidebar:
    st.markdown("# ✨ QUANTUM GLOW")
    st.caption("Your Personal Quantum Universe")
    st.divider()
    pages = ["Home", "Quantum Coin Flip", "Quantum Random Bit Generator", "Quantum Dice Simulator"]
    selected_page = st.radio(
        "NAVIGATE",
        pages,
        index=pages.index(st.session_state.page) if st.session_state.page in pages else 0,
        label_visibility="visible",
    )
    st.session_state.page = selected_page
    st.divider()
    st.markdown("### ⚛️ Session Overview")
    st.metric("🪙 Coin flips", len(st.session_state.coin_history))
    st.metric("🔢 Bit strings", len(st.session_state.bit_history))
    st.metric("🎲 Dice rolls", len(st.session_state.dice_history))
    if st.button("🗑️ Clear ALL experiment history", use_container_width=True):
        for key in ["dice_history", "coin_history", "bit_history", "coin_batch"]:
            st.session_state[key] = []
        for key in ["dice_latest", "dice_stats", "coin_latest", "bit_latest"]:
            st.session_state[key] = None
        st.rerun()

# ============================================================
# HOME PAGE
# ============================================================
if st.session_state.page == "Home":
    page_header("✨", "QUANTUM GLOW", "Explore the quantum world through three interactive experiments.")
    st.markdown("<p style='text-align:center;color:#80677D;'>Choose an experiment to begin. Each experiment includes its own operations, results and analysis.</p>", unsafe_allow_html=True)
    st.write("")
    col1, col2, col3 = st.columns(3, gap="large")
    with col1:
        st.markdown("<div class='experiment-card'><div style='font-size:48px'>🪙</div><h3>Quantum Coin Flip</h3><p>Use a Hadamard gate to create superposition and measure Heads or Tails.</p></div>", unsafe_allow_html=True)
        if st.button("OPEN COIN FLIP →", key="home_coin", use_container_width=True):
            go_to("Quantum Coin Flip")
            st.rerun()
    with col2:
        st.markdown("<div class='experiment-card'><div style='font-size:48px'>🔢</div><h3>Quantum Random Bit Generator</h3><p>Generate a random binary string using quantum measurement.</p></div>", unsafe_allow_html=True)
        if st.button("OPEN RANDOM BITS →", key="home_bits", use_container_width=True):
            go_to("Quantum Random Bit Generator")
            st.rerun()
    with col3:
        st.markdown("<div class='experiment-card'><div style='font-size:48px'>🎲</div><h3>Quantum Dice Simulator</h3><p>Roll a fair six-sided quantum die and study its probability distribution.</p></div>", unsafe_allow_html=True)
        if st.button("OPEN DICE SIMULATOR →", key="home_dice", use_container_width=True):
            go_to("Quantum Dice Simulator")
            st.rerun()

    st.divider()
    st.header("📊 Live Quantum Dashboard")
    a, b, c, d = st.columns(4)
    a.metric("🪙 Coin flips", len(st.session_state.coin_history))
    b.metric("🔢 Bit strings", len(st.session_state.bit_history))
    c.metric("🎲 Dice rolls", len(st.session_state.dice_history))
    d.metric("⚛️ Total experiments", len(st.session_state.coin_history) + len(st.session_state.bit_history) + len(st.session_state.dice_history))
    st.subheader("🌷 Your Quantum Journey")
    st.write("Your experiment counts update as you use each module. Choose any card above or use the sidebar to navigate.")

# ============================================================
# COIN FLIP PAGE
# ============================================================
elif st.session_state.page == "Quantum Coin Flip":
    page_header("🪙", "QUANTUM COIN FLIP", "A one-qubit experiment using superposition and measurement.")
    st.write("A Hadamard (H) gate puts the qubit into an equal superposition. Measuring it produces 0 (Tails) or 1 (Heads).")
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.subheader("⚛️ Quantum Circuit")
        coin_circuit = QuantumCircuit(1, 1)
        coin_circuit.h(0)
        coin_circuit.measure(0, 0)
        st.code(coin_circuit.draw(output="text"))
        if st.button("✨ FLIP THE QUANTUM COIN", use_container_width=True):
            outcome = quantum_coin_flip()
            st.session_state.coin_latest = outcome
            st.session_state.coin_history.append(outcome)
        if st.session_state.coin_latest is not None:
            if st.session_state.coin_latest == 1:
                st.markdown("# 👑 HEADS")
            else:
                st.markdown("# 🌙 TAILS")
            st.caption(f"Measured quantum bit: {st.session_state.coin_latest}")
        else:
            st.info("Press the button to perform your first quantum coin flip.")
        st.divider()
        st.subheader("🔁 Batch Coin Flip")
        flip_count = st.number_input("Number of flips for analysis", min_value=10, max_value=5000, value=100, step=10)
        if st.button("📈 RUN COIN FLIP ANALYSIS", use_container_width=True):
            with st.spinner("Running quantum measurements..."):
                batch = quantum_coin_batch(int(flip_count))
            st.session_state.coin_batch = batch
            st.session_state.coin_history.extend(batch)
            st.success(f"Completed {len(batch)} quantum coin flips.")
    with right:
        st.subheader("📊 Coin Flip Statistics")
        data = st.session_state.coin_batch if st.session_state.coin_batch else st.session_state.coin_history
        if data:
            tails = data.count(0)
            heads = data.count(1)
            total = len(data)
            m1, m2 = st.columns(2)
            m1.metric("🌙 Tails", tails)
            m2.metric("👑 Heads", heads)
            chart = pd.DataFrame({"Outcome": ["Tails (0)", "Heads (1)"], "Measurements": [tails, heads]})
            st.bar_chart(chart, x="Outcome", y="Measurements", color="#C06C9B")
            st.subheader("Experimental vs Theoretical Probability")
            rows = []
            for name, count in [("Tails (0)", tails), ("Heads (1)", heads)]:
                actual = count / total * 100
                rows.append({"Outcome": name, "Theoretical (%)": 50.0, "Experimental (%)": round(actual, 2), "Difference (%)": round(abs(actual - 50), 2)})
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            st.caption(f"Analysis uses {total} results. The ideal theoretical probability is 50% for each outcome.")
        else:
            st.info("Flip the coin or run a batch to see the analysis here.")
        st.subheader("🕘 Recent Coin Results")
        if st.session_state.coin_history:
            recent = st.session_state.coin_history[-20:][::-1]
            st.dataframe(pd.DataFrame({"Recent flip": range(1, len(recent) + 1), "Outcome": ["Heads" if x else "Tails" for x in recent], "Measured bit": recent}), use_container_width=True, hide_index=True)
        else:
            st.caption("Your recent results will appear here.")

# ============================================================
# RANDOM BIT GENERATOR PAGE
# ============================================================
elif st.session_state.page == "Quantum Random Bit Generator":
    page_header("🔢", "QUANTUM RANDOM BIT GENERATOR", "Generate binary strings from quantum measurement outcomes.")
    st.write("Each qubit is prepared in superposition using a Hadamard gate. Measurement converts the quantum state into a classical 0 or 1 bit.")
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        number_of_bits = st.slider("Choose the number of random bits", min_value=1, max_value=16, value=8)
        st.subheader("⚛️ Quantum Circuit Preview")
        preview = QuantumCircuit(number_of_bits, number_of_bits)
        preview.h(range(number_of_bits))
        preview.measure(range(number_of_bits), range(number_of_bits))
        st.code(preview.draw(output="text"))
        if st.button("💫 GENERATE RANDOM BITS", use_container_width=True):
            bits = quantum_random_bits(int(number_of_bits))
            st.session_state.bit_latest = bits
            st.session_state.bit_history.append(bits)
        if st.session_state.bit_latest is not None:
            st.subheader("Your Latest Random Result")
            st.code(f"Binary:  {st.session_state.bit_latest}\nDecimal: {int(st.session_state.bit_latest, 2)}")
            st.success("A new quantum random bit string has been generated!")
    with right:
        st.subheader("📊 Bit Analysis")
        if st.session_state.bit_latest is not None:
            bits = st.session_state.bit_latest
            zeros = bits.count("0")
            ones = bits.count("1")
            total = len(bits)
            a, b = st.columns(2)
            a.metric("0️⃣ Zeros", zeros)
            b.metric("1️⃣ Ones", ones)
            bit_df = pd.DataFrame({"Bit": ["0", "1"], "Count": [zeros, ones]})
            st.bar_chart(bit_df, x="Bit", y="Count", color="#A78BFA")
            st.write(f"Zero percentage: **{zeros / total * 100:.2f}%**")
            st.write(f"One percentage: **{ones / total * 100:.2f}%**")
            st.caption("For a short bit string, the percentages can vary. Over many measurements, each bit is expected to be close to 50%.")
        else:
            st.info("Generate a bit string to see its analysis.")
        st.subheader("🕘 Generated Bit-String History")
        if st.session_state.bit_history:
            history_rows = [{"Generation": i + 1, "Binary": value, "Decimal": int(value, 2), "Length": len(value)} for i, value in enumerate(st.session_state.bit_history[::-1][:20])]
            st.dataframe(pd.DataFrame(history_rows), use_container_width=True, hide_index=True)
            history_csv = pd.DataFrame([{"Binary": value, "Decimal": int(value, 2), "Length": len(value)} for value in st.session_state.bit_history]).to_csv(index=False)
            st.download_button("📥 Download Bit History (CSV)", history_csv, file_name="quantum_random_bits.csv", mime="text/csv", use_container_width=True)
        else:
            st.caption("Your generated strings will appear here.")

# ============================================================
# DICE SIMULATOR PAGE
# ============================================================
elif st.session_state.page == "Quantum Dice Simulator":
    page_header("🎲", "QUANTUM DICE SIMULATOR", "A three-qubit quantum experiment that simulates a fair six-sided die.")
    st.write("Three Hadamard gates create eight equally likely binary outcomes. Rejection sampling discards 110 and 111, then maps 000–101 to dice faces 1–6.")
    roll_col, circuit_col = st.columns([1, 1], gap="large")
    with roll_col:
        st.subheader("🎲 Roll Your Quantum Dice")
        if st.button("✨ ROLL THE QUANTUM DICE ✨", use_container_width=True):
            result = quantum_dice()
            st.session_state.dice_history.append(result)
            st.session_state.dice_latest = result
            placeholder = st.empty()
            for i in range(12):
                placeholder.markdown(f"<div style='text-align:center'><h1 style='font-size:100px;color:#C06C9B'>{list(DICE_FACES.values())[i % 6]}</h1><h3>Rolling...</h3></div>", unsafe_allow_html=True)
                time.sleep(0.08)
            placeholder.markdown(f"<div style='text-align:center;background:linear-gradient(120deg,#F8E5F1,#EEE6FC);padding:22px;border-radius:20px'><h1 style='font-size:115px'>{DICE_FACES[result]}</h1><h2>Your Result: {result}</h2><p>✨ Quantum magic in action!</p></div>", unsafe_allow_html=True)
            st.success(f"Your quantum dice result is {result}.")
        elif st.session_state.dice_latest is not None:
            st.markdown(f"<div style='text-align:center'><h1 style='font-size:100px'>{DICE_FACES[st.session_state.dice_latest]}</h1><h3>Latest Result: {st.session_state.dice_latest}</h3></div>", unsafe_allow_html=True)
        else:
            st.info("Press the button to start rolling your quantum dice.")
    with circuit_col:
        st.subheader("⚛️ Three-Qubit Quantum Circuit")
        st.code(circuit_text(3))
        st.caption("H = Hadamard gate · M = Measurement")

    st.divider()
    st.header("📊 Your Dice Statistics")
    history = st.session_state.dice_history
    if history:
        total = len(history)
        counts = {face: history.count(face) for face in range(1, 7)}
        a, b, c = st.columns(3)
        a.metric("🎲 Total rolls", total)
        b.metric("⭐ Latest result", st.session_state.dice_latest)
        c.metric("💎 Unique numbers", f"{len(set(history))}/6")
        freq = pd.DataFrame({"Dice Number": list(range(1, 7)), "Frequency": [counts[n] for n in range(1, 7)]})
        st.bar_chart(freq, x="Dice Number", y="Frequency", color="#C06C9B")
        recent = pd.DataFrame({"Roll Number": range(1, total + 1), "Dice Result": history})
        st.subheader("🎀 Recent Roll History")
        st.dataframe(recent.iloc[::-1].head(15), use_container_width=True, hide_index=True)
    else:
        st.info("Roll the dice to generate statistics and history.")

    st.divider()
    st.header("📈 Quantum Probability Analysis")
    st.write("Generate 1,000 accepted quantum outcomes to study the probability distribution.")
    if st.button("📈 GENERATE 1,000-ROLL PROBABILITY ANALYSIS", use_container_width=True):
        with st.spinner("Analyzing 1,000 accepted quantum rolls..."):
            st.session_state.dice_stats = generate_dice_statistics(1000)
        st.success("Probability analysis completed!")
    if st.session_state.dice_stats is not None:
        stats = st.session_state.dice_stats
        stats_df = pd.DataFrame({"Dice Number": list(range(1, 7)), "Frequency": [stats[i] for i in range(1, 7)]})
        st.subheader("Dice Frequency Distribution")
        st.bar_chart(stats_df, x="Dice Number", y="Frequency", color="#A78BFA")
        st.subheader("Probability Percentage")
        for number in range(1, 7):
            percentage = stats[number] / 10
            st.write(f"Dice {number}: **{stats[number]} times ({percentage:.2f}%)**")
        st.info("Theoretical probability for each number: 16.67%.")
        theoretical = 100 / 6
        comparison = pd.DataFrame([
            {"Dice Number": n, "Theoretical (%)": round(theoretical, 2), "Experimental (%)": round(stats[n] / 10, 2), "Difference (%)": round(abs(stats[n] / 10 - theoretical), 2)}
            for n in range(1, 7)
        ])
        st.subheader("⚖️ Fairness Test")
        st.dataframe(comparison, use_container_width=True, hide_index=True)
        line_df = pd.DataFrame({"Theoretical": [theoretical] * 6, "Experimental": [stats[n] / 10 for n in range(1, 7)]}, index=range(1, 7))
        st.line_chart(line_df)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Dice Number", "Frequency", "Experimental Probability (%)", "Theoretical Probability (%)"])
        for number in range(1, 7):
            writer.writerow([number, stats[number], round(stats[number] / 10, 2), round(theoretical, 2)])
        st.download_button("💗 DOWNLOAD DICE ANALYSIS REPORT (CSV)", output.getvalue(), file_name="quantum_dice_report.csv", mime="text/csv", use_container_width=True)
    else:
        st.info("Run the probability analysis to see the frequency chart, fairness test and CSV report.")

# ============================================================
# FOOTER
# ============================================================
st.divider()
st.markdown(
    "<div style='text-align:center;padding:12px'><h3 style='color:#C06C9B'>💗 QUANTUM GLOW</h3><p>Powered by Python, Qiskit and Streamlit</p><p>Where Quantum Physics Meets Fun ✨</p></div>",
    unsafe_allow_html=True,
)

