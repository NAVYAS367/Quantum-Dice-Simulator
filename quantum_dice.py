
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

def roll_dice():
    simulator = AerSimulator()

    while True:
        # Create 3 qubits and 3 classical bits
        circuit = QuantumCircuit(3, 3)

        # Apply Hadamard gates
        circuit.h([0, 1, 2])

        # Measure the qubits
        circuit.measure([0, 1, 2], [0, 1, 2])

        # Execute the circuit
        compiled = transpile(circuit, simulator)
        result = simulator.run(compiled, shots=1).result()

        counts = result.get_counts()
        binary = list(counts.keys())[0]

        # Convert binary to decimal
        number = int(binary, 2)

        # Accept only 0 to 5
        if number < 6:
            return number + 1


dice_result = roll_dice()

print("🎲 Quantum Dice Result:", dice_result)
