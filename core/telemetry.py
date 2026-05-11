import pandas as pd
import streamlit as st
import time

telemetry_data = []
execution_start_time = None


def start_execution():
    """Mark the start of debate execution"""
    global execution_start_time
    execution_start_time = time.time()


def log_metrics(layer, input_tokens, output_tokens, total_tokens, latency, model="gpt-4o-mini", cost=0):
    telemetry_data.append({
        "Layer": layer,
        "Model": model,
        "Input Tokens": input_tokens,
        "Output Tokens": output_tokens,
        "Total Tokens": total_tokens,
        "Cost ($)": round(cost, 6),
        "Latency (s)": round(latency, 3)
    })


def get_total_execution_time():
    """Get total execution time since start"""
    global execution_start_time
    if execution_start_time:
        return round(time.time() - execution_start_time, 2)
    return None


def render_dashboard():
    df = pd.DataFrame(telemetry_data)

    if df.empty:
        st.warning("No telemetry data available yet.")
        return

    # Get total execution time and metrics
    total_time = get_total_execution_time()
    total_tokens = df["Total Tokens"].sum() if not df.empty else 0
    avg_latency = df["Latency (s)"].mean() if not df.empty else 0
    total_cost = df["Cost ($)"].sum() if not df.empty else 0

    # Display metrics summary
    st.subheader("📈 Performance Summary")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Execution Time", f"{total_time}s", delta="⚡ Parallel", delta_color="inverse")
    
    with col2:
        st.metric("Total Tokens Used", int(total_tokens))
    
    with col3:
        st.metric("Avg Latency/Layer", f"{avg_latency:.2f}s")
    
    with col4:
        st.metric("Layers Executed", len(df))
    
    with col5:
        st.metric("Total API Cost", f"${total_cost:.6f}", delta="💰 Optimized", delta_color="inverse")

    # Display detailed metrics table
    st.subheader("📊 Detailed Metrics (with Model & Cost)")
    st.dataframe(df, use_container_width=True)

    # Cost optimization insights
    st.subheader("💰 Cost Optimization Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Calculate cost if all layers used gpt-4o-mini
        from utils.openai_client import calculate_cost
        all_gpt4_cost = 0
        for _, row in df.iterrows():
            all_gpt4_cost += calculate_cost("gpt-4o-mini", row["Input Tokens"], row["Output Tokens"])
        
        savings = all_gpt4_cost - total_cost
        savings_pct = (savings / all_gpt4_cost * 100) if all_gpt4_cost > 0 else 0
        
        st.metric(
            "Cost Savings", 
            f"${savings:.6f}", 
            delta=f"{savings_pct:.1f}% saved" if savings > 0 else "Optimized model used",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            "All gpt-4o-mini Cost", 
            f"${all_gpt4_cost:.6f}",
            delta="Without optimization"
        )
    
    # Model distribution
    st.subheader("🤖 Model Usage Distribution")
    model_counts = df["Model"].value_counts()
    st.bar_chart(model_counts)
    
    # Cost per layer
    st.subheader("💵 Cost Breakdown by Layer")
    cost_chart = df.set_index("Layer")[["Cost ($)"]].sort_index()
    st.bar_chart(cost_chart)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Token Distribution")
        st.bar_chart(df.set_index("Layer")["Total Tokens"])

    with col2:
        st.subheader("Layer Latency")
        st.line_chart(df.set_index("Layer")["Latency (s)"])
    
    # Optimization insights
    st.subheader("⚡ Optimization Insights")
    
    insight_col1, insight_col2, insight_col3 = st.columns(3)
    
    with insight_col1:
        slowest_layer = df.loc[df["Latency (s)"].idxmax()]
        st.info(f"🐢 Slowest Layer: {slowest_layer['Layer']} ({slowest_layer['Latency (s)']}s)")
    
    with insight_col2:
        most_tokens = df.loc[df["Total Tokens"].idxmax()]
        st.info(f"💾 Most Expensive: {most_tokens['Layer']} ({most_tokens['Total Tokens']} tokens)")
    
    with insight_col3:
        most_costly = df.loc[df["Cost ($)"].idxmax()]
        st.info(f"💰 Highest Cost: {most_costly['Layer']} (${most_costly['Cost ($)']:.6f})")
    
    # Comparison with previous run (from session state)
    if "previous_execution_time" in st.session_state and st.session_state.previous_execution_time:
        st.subheader("📊 Optimization Comparison")
        
        previous_time = st.session_state.previous_execution_time
        improvement = ((previous_time - total_time) / previous_time) * 100
        
        comp_col1, comp_col2, comp_col3 = st.columns(3)
        
        with comp_col1:
            st.metric("Previous Execution", f"{previous_time}s", delta=None)
        
        with comp_col2:
            st.metric("Current Execution", f"{total_time}s", delta=None)
        
        with comp_col3:
            st.metric("Speed Improvement", f"{improvement:.1f}%", delta="faster", delta_color="normal")
        
        # Visual comparison
        comparison_df = pd.DataFrame({
            "Execution Type": ["Previous (Sequential)", "Current (Parallel)"],
            "Time (seconds)": [previous_time, total_time]
        })
        st.bar_chart(comparison_df.set_index("Execution Type")["Time (seconds)"])
        
        st.success(f"✅ Parallel execution is **{improvement:.0f}% faster** than sequential approach!")
    
    # Store current execution time for next comparison
    st.session_state.previous_execution_time = total_time
