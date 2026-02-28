import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from logic import build_qcbm, run_quantum_sampler, map_bitstrings_to_returns

# --- Set Page Config ---
st.set_page_config(
    page_title="Quantum Stock Risk Analysis",
    page_icon="⚛️",
    layout="wide"
)

# --- Educational Note ---
def display_educational_note():
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
### Educational Note
**The Born Rule:** In quantum mechanics, the Born Rule states that the probability of measuring a quantum system in a particular state is proportional to the square of its amplitude. In our QCBM, we use this rule to sample stock return probabilities.

**Market Entanglement:** CNOT gates are used to create entanglement between qubits. This simulates the intricate correlations and dependencies found in real financial markets, capturing complex risk dynamics beyond simple classical models.
""")

display_educational_note()

# --- Header ---
st.title("⚛️ Quantum Stock Risk Analysis")
st.markdown("""
**Amrita QuantumLeap Bootcamp 2026**
Welcome to the Quantum Stock Risk Analysis app! Enter a stock ticker to see its risk metrics and a simulated quantum distribution.
""")

# --- Sidebar ---
st.sidebar.header("User Input")
ticker_input = st.sidebar.text_input("Enter Stock Ticker (e.g., TSLA, NVDA):", "AAPL")
run_analysis = st.sidebar.button("Run Quantum Analysis")

def load_data(ticker):
    """Fetches 2-year historical data from yfinance"""
    try:
        data = yf.download(ticker, period="2y", interval="1d")
        if data.empty:
            return None, "No data found for the ticker. Please check the symbol and try again."

        # Calculate daily returns using 'Adj Close' if available, otherwise 'Close'
        if 'Adj Close' in data.columns:
            prices = data['Adj Close']
        elif 'Close' in data.columns:
            prices = data['Close']
        else:
            return None, "Price data not found in the downloaded dataset."

        returns = prices.pct_change().dropna()

        # Handle case where returns is a DataFrame (MultiIndex issues with yf)
        if isinstance(returns, pd.DataFrame):
            returns = returns.iloc[:, 0]

        return returns, None
    except Exception as e:
        return None, f"Error fetching data: {str(e)}"

if run_analysis:
    if not ticker_input:
        st.error("Please enter a valid stock ticker.")
    else:
        with st.spinner(f"Fetching data and running quantum analysis for {ticker_input.upper()}..."):
            returns, error = load_data(ticker_input.upper())

            if error:
                st.error(error)
            else:
                # --- Classical Calculations ---
                mu = returns.mean()
                sigma = returns.std()
                classical_var_95 = np.percentile(returns, 5) # 5th percentile for 95% confidence VaR

                # --- Quantum Calculations ---
                qc = build_qcbm(mu, sigma)
                counts = run_quantum_sampler(qc, shots=1024)
                quantum_returns = map_bitstrings_to_returns(counts, mu, sigma)
                quantum_var_95 = np.percentile(quantum_returns, 5)

                # --- Top Row: Big, bold numbers ---
                st.markdown("### Risk Metrics")
                col1, col2, col3, col4 = st.columns(4)

                # Format metrics
                col1.metric("Historical Mean (Daily)", f"{mu:.4%}")
                col2.metric("Historical Volatility (Daily)", f"{sigma:.4%}")
                col3.metric("Classical 95% VaR", f"{classical_var_95:.4%}", help="Estimated maximum loss with 95% confidence (Historical).")
                col4.metric("Quantum 95% VaR", f"{quantum_var_95:.4%}", help="Estimated maximum loss with 95% confidence (Quantum QCBM).")

                # --- Middle Row: Circuit Visualization ---
                st.markdown("---")
                st.markdown("### Quantum Circuit Diagram")
                st.write("This 4-qubit Quantum Circuit Born Machine (QCBM) simulates market behavior. H gates create superposition, RY/RZ map mean and volatility, and CNOT gates simulate market entanglement.")

                # Generate circuit diagram using mpl
                fig_circuit = qc.draw('mpl')
                st.pyplot(fig_circuit)

                # --- Bottom Row: Risk Comparison ---
                st.markdown("---")
                st.markdown("### Risk Comparison: Classical vs. Quantum Distribution")

                fig_dist, ax = plt.subplots(figsize=(10, 5))

                # Classical histogram
                ax.hist(returns, bins=50, alpha=0.6, label='Historical Returns (Classical)', color='blue', density=True)

                # Quantum histogram
                ax.hist(quantum_returns, bins=30, alpha=0.6, label='QCBM Simulated Returns (Quantum)', color='purple', density=True)

                ax.axvline(classical_var_95, color='darkblue', linestyle='dashed', linewidth=2, label=f'Classical 95% VaR: {classical_var_95:.2%}')
                ax.axvline(quantum_var_95, color='darkmagenta', linestyle='dashed', linewidth=2, label=f'Quantum 95% VaR: {quantum_var_95:.2%}')

                ax.set_title(f"Return Distribution: {ticker_input.upper()}")
                ax.set_xlabel("Daily Return")
                ax.set_ylabel("Density")
                ax.legend()

                st.pyplot(fig_dist)

                # --- Final Summary Table & Download ---
                st.markdown("---")
                st.markdown("### Executive Summary")

                summary_data = {
                    "Metric": ["Historical Mean", "Historical Volatility", "Classical 95% VaR", "Quantum 95% VaR"],
                    "Value (%)": [f"{mu*100:.4f}", f"{sigma*100:.4f}", f"{classical_var_95*100:.4f}", f"{quantum_var_95*100:.4f}"]
                }
                summary_df = pd.DataFrame(summary_data)
                st.table(summary_df)

                # Download CSV Report
                csv = summary_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Report as CSV",
                    data=csv,
                    file_name=f"{ticker_input.upper()}_quantum_risk_report.csv",
                    mime="text/csv",
                )
