
import streamlit as st
import time
import csv
import io
import pandas as pd

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Quantum Glow | Dice Simulator",
    page_icon="🎲",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "history" not in st.session_state:
    st.session_state.history = []

if "latest" not in st.session_state:
    st.session_state.latest = None

if "stats" not in st.session_state:
    st.session_state.stats = None


# ==========================================
# CUSTOM CSS DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #FFF8FC,
        #F6ECFA,
        #FCEEF5
    );
    color: #493447;
}

h1 {
    color: #A34F83 !important;
    font-weight: 800;
}

h2, h3 {
    color: #A45D8D !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        #FFFFFF,
        #F8E5F1
    );
    border: 1px solid #E8C9DD;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0 4px 15px #EAD5E5;
}

div.stButton > button {
    background: linear-gradient(
        90deg,
        #C06C9B,
        #A78BFA
    );
    color: white;
    border: none;
    border-radius: 14px;
    font-weight: bold;
    padding: 12px;
    transition: 0.3s;
}

div.stButton > button:hover {
    background: linear-gradient(
        90deg,
        #A34F83,
        #8665D8
    );
    color: white;
    border: none;
}

div[data-testid="stProgressBar"] > div > div {
    background-color: #C06C9B;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DICE FACES
# ==========================================

dice_faces = {
    1: "⚀",
    2: "⚁",
    3: "⚂",
    4: "⚃",
    5: "⚄",
    6: "⚅"
}


# ==========================================
# QUANTUM DICE FUNCTION
# ==========================================

def quantum_dice():

    simulator = AerSimulator()

    circuit = QuantumCircuit(3, 3)

    circuit.h([0, 1, 2])

    circuit.measure([0, 1, 2], [0, 1, 2])

    compiled = transpile(circuit, simulator)

    while True:

        result = simulator.run(
            compiled,
            shots=1
        ).result()

        binary = list(result.get_counts().keys())[0]

        number = int(binary.replace(" ", ""), 2)

        if number < 6:
            return number + 1


# ==========================================
# MAIN HEADING
# ==========================================

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h1 style="font-size:42px;">
        🎲 QUANTUM GLOW
    </h1>
    <h3 style="color:#92738C;">
        Your Personal Quantum Universe ✨
    </h3>
    <p>
        Experience the magic of quantum randomness.
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()


# ==========================================
# QUANTUM CIRCUIT
# ==========================================

st.header("⚛️ Explore the Quantum Circuit")

st.write(
    "Our simulator uses three qubits. "
    "Hadamard gates create superposition, "
    "and measurement generates binary outcomes."
)

circuit = QuantumCircuit(3, 3)

circuit.h([0, 1, 2])

circuit.measure([0, 1, 2], [0, 1, 2])

st.code(circuit.draw(output="text"))

st.divider()


# ==========================================
# QUANTUM DICE ROLLING
# ==========================================

st.header("🎲 Roll Your Quantum Dice")

if st.button(
    "✨ ROLL THE QUANTUM DICE ✨",
    use_container_width=True
):

    result = quantum_dice()

    st.session_state.history.append(result)

    st.session_state.latest = result

    placeholder = st.empty()

    rolling_faces = ["⚀", "⚁", "⚂", "⚃", "⚄", "⚅"]

    for i in range(12):

        placeholder.markdown(
            f"""
            <div style="text-align:center;">
                <h1 style="
                    font-size:110px;
                    color:#C06C9B;
                ">
                    {rolling_faces[i % 6]}
                </h1>
                <h3>🎲 Rolling...</h3>
            </div>
            """,
            unsafe_allow_html=True
        )

        time.sleep(0.12)

    placeholder.markdown(
        f"""
        <div style="
            text-align:center;
            background:linear-gradient(
                120deg,#F8E5F1,#EEE6FC
            );
            padding:25px;
            border-radius:20px;
        ">
            <h1 style="font-size:130px;">
                {dice_faces[result]}
            </h1>
            <h2 style="color:#A34F83;">
                Your Result: {result}
            </h2>
            <p>✨ Quantum magic in action!</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.success(
        f"Congratulations! Your quantum result is {result}."
    )


elif st.session_state.latest is not None:

    st.markdown(
        f"""
        <div style="text-align:center;">
            <h1 style="font-size:100px;">
                {dice_faces[st.session_state.latest]}
            </h1>
            <h3>Latest Result: {st.session_state.latest}</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

else:

    st.info("Press the button to start your quantum journey!")


st.divider()


# ==========================================
# DICE STATISTICS
# ==========================================

st.header("📊 Your Dice Statistics")

history = st.session_state.history

if history:

    total = len(history)

    counts = {
        i: history.count(i)
        for i in range(1, 7)
    }

    col1, col2, col3 = st.columns(3)

    col1.metric("🎲 Total Rolls", total)

    col2.metric(
        "⭐ Latest Result",
        st.session_state.latest
    )

    col3.metric(
        "💎 Unique Numbers",
        f"{len(set(history))}/6"
    )

    st.subheader("🌸 Dice Frequency")

    frequency_df = pd.DataFrame({
        "Dice Number": list(range(1, 7)),
        "Frequency": [counts[i] for i in range(1, 7)]
    })

    st.bar_chart(
        frequency_df,
        x="Dice Number",
        y="Frequency",
        color="#C06C9B"
    )

    st.subheader("🎀 Recent Roll History")

    history_df = pd.DataFrame({
        "Roll Number": range(1, total + 1),
        "Dice Result": history
    })

    st.dataframe(
        history_df.iloc[::-1].head(10),
        use_container_width=True,
        hide_index=True
    )

    if st.button("🗑️ Clear Roll History"):

        st.session_state.history = []
        st.session_state.latest = None
        st.session_state.stats = None

        st.rerun()

else:

    st.info("Roll the dice to generate statistics.")

st.divider()


# ==========================================
# QUANTUM PROBABILITY ANALYSIS
# ==========================================

st.header("📈 Quantum Probability Analysis")

st.write(
    "Generate 1000 accepted quantum outcomes "
    "to study the probability distribution."
)


def generate_statistics():

    simulator = AerSimulator()

    circuit = QuantumCircuit(3, 3)

    circuit.h([0, 1, 2])

    circuit.measure([0, 1, 2], [0, 1, 2])

    compiled = transpile(circuit, simulator)

    dice_counts = {
        i: 0 for i in range(1, 7)
    }

    accepted = 0

    while accepted < 1000:

        result = simulator.run(
            compiled,
            shots=1500,
            memory=True
        ).result()

        outcomes = result.get_memory()

        for binary in outcomes:

            number = int(binary.replace(" ", ""), 2)

            if number < 6:

                dice_counts[number + 1] += 1

                accepted += 1

                if accepted == 1000:
                    break

    return dice_counts


if st.button("📈 Generate Probability Analysis"):

    with st.spinner("Analyzing 1000 quantum rolls..."):

        st.session_state.stats = generate_statistics()

    st.success("Probability analysis completed!")


if st.session_state.stats is not None:

    stats = st.session_state.stats

    stats_df = pd.DataFrame({
        "Dice Number": list(range(1, 7)),
        "Frequency": [stats[i] for i in range(1, 7)]
    })

    st.subheader("Dice Frequency Distribution")

    st.bar_chart(
        stats_df,
        x="Dice Number",
        y="Frequency",
        color="#A78BFA"
    )

    st.subheader("Probability Percentage")

    for number in range(1, 7):

        percentage = stats[number] / 10

        st.write(
            f"Dice {number}: {stats[number]} times "
            f"({percentage:.2f}%)"
        )

    st.info(
        "Theoretical probability for each number: 16.67%"
    )


st.divider()


# ==========================================
# FAIRNESS TEST
# ==========================================

st.header("⚖️ Quantum Dice Fairness Test")

if st.session_state.stats is not None:

    stats = st.session_state.stats

    theoretical = 100 / 6

    comparison = []

    for number in range(1, 7):

        actual = stats[number] / 10

        comparison.append({
            "Dice Number": number,
            "Theoretical (%)": round(theoretical, 2),
            "Experimental (%)": round(actual, 2),
            "Difference (%)": round(
                abs(actual - theoretical), 2
            )
        })

    st.dataframe(
        pd.DataFrame(comparison),
        use_container_width=True,
        hide_index=True
    )

    chart_df = pd.DataFrame({
        "Theoretical": [
            theoretical for i in range(6)
        ],
        "Experimental": [
            stats[i] / 10 for i in range(1, 7)
        ]
    }, index=range(1, 7))

    st.subheader("Probability Comparison")

    st.line_chart(chart_df)

else:

    st.warning(
        "Generate probability analysis first."
    )


st.divider()


# ==========================================
# DOWNLOAD REPORT
# ==========================================

st.header("📥 Download Simulation Report")

if st.session_state.stats is not None:

    stats = st.session_state.stats

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Dice Number",
        "Frequency",
        "Experimental Probability (%)",
        "Theoretical Probability (%)"
    ])

    for number in range(1, 7):

        writer.writerow([
            number,
            stats[number],
            round(stats[number] / 10, 2),
            round(100 / 6, 2)
        ])

    st.download_button(
        "💗 Download CSV Report",
        data=output.getvalue(),
        file_name="quantum_dice_report.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.info("Generate probability analysis to download your report.")


st.divider()


# ==========================================
# QUANTUM GLOW LIVE DASHBOARD
# ==========================================

st.markdown("""
<h1 style="text-align:center;">
    ✨ QUANTUM GLOW DASHBOARD
</h1>
<p style="text-align:center;">
    Your personal quantum universe 💗
</p>
""", unsafe_allow_html=True)

history = st.session_state.history

total_rolls = len(history)

if total_rolls:

    latest_result = history[-1]

    unique_numbers = len(set(history))

    counts = {
        i: history.count(i)
        for i in range(1, 7)
    }

    lucky_number = max(counts, key=counts.get)

else:

    latest_result = 0
    unique_numbers = 0
    counts = {i: 0 for i in range(1, 7)}
    lucky_number = 0


# METRIC CARDS

col1, col2, col3, col4 = st.columns(4)

col1.metric("🎲 Total Rolls", total_rolls)

col2.metric("⭐ Latest Result", latest_result or "—")

col3.metric("💎 Unique Numbers", f"{unique_numbers}/6")

col4.metric("👑 Most Frequent", lucky_number or "—")


# FREQUENCY CHART

st.subheader("🌸 Dice Frequency Distribution")

if total_rolls:

    dashboard_df = pd.DataFrame({
        "Dice Number": list(range(1, 7)),
        "Frequency": [counts[i] for i in range(1, 7)]
    })

    st.bar_chart(
        dashboard_df,
        x="Dice Number",
        y="Frequency",
        color="#C06C9B"
    )

else:

    st.info("Your chart will appear after your first roll.")


# INDIVIDUAL PROGRESS

st.subheader("💗 Number-by-Number Performance")

for number in range(1, 7):

    percentage = (
        counts[number] / total_rolls
        if total_rolls else 0
    )

    st.write(
        f"{dice_faces[number]} Dice {number}: "
        f"{counts[number]} rolls"
    )

    st.progress(percentage)


# RECENT ROLL CARDS

st.subheader("🎀 Recent Lucky Rolls")

if total_rolls:

    recent = history[-10:][::-1]

    columns = st.columns(5)

    for index, result in enumerate(recent):

        with columns[index % 5]:

            st.markdown(
                f"""
                <div style="
                    background:linear-gradient(
                        135deg,#F8E5F1,#EEE6FC
                    );
                    border:1px solid #E8C9DD;
                    border-radius:16px;
                    padding:12px 5px;
                    text-align:center;
                    margin-bottom:10px;
                ">
                    <div style="font-size:35px;">
                        {dice_faces[result]}
                    </div>
                    <b style="color:#A34F83;">
                        Roll {total_rolls-index}
                    </b>
                    <p style="color:#744B69;">
                        Result: {result}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

else:

    st.info("Your recent results will appear here.")


# ACTIVITY SUMMARY

st.subheader("🌷 Your Quantum Journey")

if total_rolls:

    st.success(
        f"You completed {total_rolls} rolls and "
        f"discovered {unique_numbers} different numbers!"
    )

else:

    st.info("Start rolling to discover your quantum journey!")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h3 style="color:#C06C9B;">
        💗 QUANTUM GLOW
    </h3>
    <p>Powered by Python, Qiskit and Streamlit</p>
    <p>Where Quantum Physics Meets Fun ✨</p>
</div>
""", unsafe_allow_html=True)
