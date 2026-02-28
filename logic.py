import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

def build_qcbm(mu, sigma):
    """
    A 4-qubit Quantum Circuit Born Machine (QCBM).
    Maps stock parameters mu and sigma to RY/RZ rotation angles.
    """
    num_qubits = 4
    qc = QuantumCircuit(num_qubits)

    # Base normalization for angles
    # In a full QCBM this would be trained. Here we just map mu and sigma
    # to rotation angles for demonstration purposes.
    # We use abs() to ensure valid float multiplication, though real angles can be negative.
    # Scale parameters appropriately.
    angle_ry = float(mu) * 100.0
    angle_rz = float(sigma) * 10.0

    # 1. Apply H gates to create initial superposition
    for i in range(num_qubits):
        qc.h(i)

    # 2. Apply RY and RZ gates parameterized by mu and sigma
    for i in range(num_qubits):
        qc.ry(angle_ry + i * 0.1, i)
        qc.rz(angle_rz + i * 0.1, i)

    # 3. Apply CNOT gates to create entanglement (simulating market correlations)
    for i in range(num_qubits - 1):
        qc.cx(i, i + 1)

    # Add a final CNOT to close the chain
    qc.cx(num_qubits - 1, 0)

    # Measure all qubits
    qc.measure_all()

    return qc

def run_quantum_sampler(qc, shots=1024):
    """
    Runs the quantum circuit using AerSimulator to generate samples.
    """
    sim = AerSimulator()
    # Transpile the circuit for the simulator
    qc_compiled = transpile(qc, sim)

    # Run the simulation
    result = sim.run(qc_compiled, shots=shots).result()
    counts = result.get_counts()

    return counts

def map_bitstrings_to_returns(counts, mu, sigma):
    """
    Convert quantum bitstrings back into the stock return range [mu-3sigma, mu+3sigma].
    For 4 qubits, there are 16 possible states (0 to 15).
    """
    num_states = 16
    min_return = mu - 3 * sigma
    max_return = mu + 3 * sigma

    # Generate linear mapping from 0-15 to [min_return, max_return]
    mapped_values = np.linspace(min_return, max_return, num_states)

    simulated_returns = []

    for bitstring, count in counts.items():
        # Convert binary string to integer
        state_idx = int(bitstring, 2)

        # Map to corresponding return value
        mapped_return = mapped_values[state_idx]

        # Add to the simulated returns array based on the count
        simulated_returns.extend([mapped_return] * count)

    return np.array(simulated_returns)
