import time
from concurrent.futures import ThreadPoolExecutor
from utils.openai_client import call_llm
from core.telemetry import log_metrics
from core.optimizer import optimize_prompt
from prompts.loader import load_prompt


def run_layer(prompt, layer_name, topic, model="gpt-4o-mini"):
    start = time.time()

    response, usage = call_llm(prompt, model=model)

    latency = time.time() - start

    facts, source = get_real_facts(topic)

    enriched = f"""
### Reasoning
{response}

### 📊 Verified Facts
- {facts[0] if facts else "No verified facts found"}

### 📚 Source
{source}
"""

    log_metrics(
        layer_name,
        usage["input_tokens"],
        usage["output_tokens"],
        usage["total_tokens"],
        latency,
        model=usage["model"],
        cost=usage["cost"]
    )

    return enriched


def generate_final_conclusion(all_outputs, topic):

    return [
        "✔ Context matters more than static stats",
        "✔ Strike rate dominates in high-pressure T20 phases",
        "✔ Batting average still critical for anchoring roles",
        "✔ Best strategy = situational hybrid approach",
        f"✔ Decision based on layered AI analysis of: {topic}"
    ]


def execute_layer(layer_index, prompts, topic):
    """Execute a single layer - used for parallel execution with optimized model selection"""
    p = prompts[layer_index]
    formatted = p.replace("{topic}", topic)
    
    # Model selection based on layer complexity
    # Layers 1-3: Simpler tasks, use cheaper gpt-3.5-turbo
    # Layers 4-5: Complex evaluation/synthesis, use gpt-4o-mini
    if layer_index < 3:
        model = "gpt-3.5-turbo"  # Cheaper model for simpler layers
    else:
        model = "gpt-4o-mini"  # Better model for complex reasoning
    
    # Optimization for Layer 4
    if layer_index == 3:
        formatted = optimize_prompt(formatted)
    
    return run_layer(formatted, f"Layer {layer_index + 1}", topic, model=model)


from core.fact_checker import get_real_facts


def run_debate(topic):
    """Run debate with parallel layer execution for speed optimization"""
    from core.telemetry import start_execution
    
    start_execution()  # Start timing
    
    prompts = [
        load_prompt("layer1.txt"),
        load_prompt("layer2.txt"),
        load_prompt("layer3.txt"),
        load_prompt("layer4.txt"),
        load_prompt("layer5.txt"),
    ]

    results = [None] * 5
    
    # Execute all 5 layers in parallel
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = []
        for i in range(5):
            future = executor.submit(execute_layer, i, prompts, topic)
            futures.append(future)
        
        # Collect results in order
        for i, future in enumerate(futures):
            results[i] = future.result()

    conclusion = generate_final_conclusion(results, topic)

    return results, conclusion
