import streamlit as st
from core.engine import run_debate
from core.telemetry import render_dashboard

st.set_page_config(page_title="AI Sports Debater", layout="wide")

st.title("🏏 AI Sports Debate Strategist")

# Initialize session state for results
if "debate_results" not in st.session_state:
    st.session_state.debate_results = None
if "debate_conclusion" not in st.session_state:
    st.session_state.debate_conclusion = None
if "previous_execution_time" not in st.session_state:
    st.session_state.previous_execution_time = None

topic = st.text_input(
    "Enter any Cricket / Sports Debate Topic",
    placeholder="e.g., Kohli vs Rohit in T20, Spin vs Pace, IPL Impact Player rule"
)

if st.button("Generate Debate"):

    if not topic:
        st.warning("Please enter a topic.")
        st.stop()

    # Clear previous telemetry data for fresh metrics
    from core.telemetry import telemetry_data
    telemetry_data.clear()
    
    results, conclusion = run_debate(topic)
    
    # Store results in session state
    st.session_state.debate_results = results
    st.session_state.debate_conclusion = conclusion

# Display results only if they exist in session state
if st.session_state.debate_results is not None:
    results = st.session_state.debate_results
    conclusion = st.session_state.debate_conclusion
    
    st.divider()

    tabs = st.tabs(["Conclusion"])

    for tab in tabs:
        with tab:
            # Extract only the Final Balanced Conclusion section from Layer 5
            layer5_output = results[4]
            lines = layer5_output.split('\n')
            try:
                # Find the Final Balanced Conclusion section
                conclusion_start = None
                conclusion_end = None
                
                for i, line in enumerate(lines):
                    if "Final Balanced Conclusion" in line:
                        conclusion_start = i
                    if conclusion_start is not None and i > conclusion_start and line.startswith('##') and "When" in line:
                        conclusion_end = i
                        break
                
                if conclusion_start is not None:
                    if conclusion_end is None:
                        conclusion_text = '\n'.join(lines[conclusion_start:])
                    else:
                        conclusion_text = '\n'.join(lines[conclusion_start:conclusion_end])
                else:
                    # Fallback: extract between Reasoning and Verified Facts
                    reasoning_idx = next(i for i, line in enumerate(lines) if line.startswith('### Reasoning'))
                    facts_idx = next(i for i, line in enumerate(lines) if line.startswith('### 📊 Verified Facts'))
                    conclusion_text = '\n'.join(lines[reasoning_idx + 1:facts_idx])
                
                conclusion_text = conclusion_text.replace("Synthesis of Reasoning", "Conclusion")
                st.markdown(conclusion_text)
            except (StopIteration, ValueError):
                st.markdown(layer5_output)  # Fallback to full output

    st.subheader("🧠 Multi-Layer Reasoning Based on SCIPAB")

    # Dropdown for Layer selection
    selected_layer = st.selectbox("Select Layer to View", ["Layer 1", "Layer 2", "Layer 3", "Layer 4", "Layer 5"])

    layer_index = int(selected_layer.split()[-1]) - 1  # Get index from "Layer X"
    
    # SCIPAB mapping for each layer
    scipab_mapping = {
        0: "**SCIPAB Focus**: Situation + Complication",
        1: "**SCIPAB Focus**: Position + Analysis",
        2: "**SCIPAB Focus**: Balance & Counterarguments",
        3: "**SCIPAB Focus**: Implication + Analysis",
        4: "**SCIPAB Focus**: Benefit (Final Strategy)"
    }
    
    st.info(scipab_mapping[layer_index])
    st.markdown(results[layer_index])

    st.divider()

    st.subheader("📊 Telemetry Dashboard")
    render_dashboard()
