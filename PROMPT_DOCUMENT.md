# AI Sports Debate Strategist — Prompt Design Document

## Overview

This document describes the prompt architecture and prompt engineering strategy used in the Sports Debater project. The system uses a layered prompt chain to generate structured reasoning for cricket and sports debate topics, especially around T20 metrics like strike rate versus batting average.

The main idea is to split the debate into five sequential layers, each with a clear purpose and expected output. This improves reasoning quality, reduces bias, and enables richer AI analysis.

---

## Prompt Architecture

The prompt system is built on five layers:

1. **Layer 1 — Situation + Complication**
2. **Layer 2 — Position + Analysis**
3. **Layer 3 — Balance**
4. **Layer 4 — Implication + Analysis**
5. **Layer 5 — Benefit / Final Strategy**

Each layer has its own prompt file in `prompts/` and is executed by `core/engine.py`.

### Core Flow

- Load prompt templates from `prompts/layer1.txt` through `prompts/layer5.txt`
- Replace `{topic}` with the user-provided debate topic
- Apply optimization for Layer 4
- Call the OpenAI model for each layer
- Enrich output with verified facts and source information
- Log telemetry for each layer

---

## Prompt Files and Design

### `prompts/layer1.txt`

**Purpose:** Establish the debate context and define key concepts without taking a position.

**Prompt:**
```
Analyze the topic: {topic}

Define:
- Key cricket concepts
- Strike rate vs average in T20
- Contextual assumptions

Do NOT take a position.

Output: Situation + Complication
```

**Design Notes:**
- Encourages a neutral overview
- Emphasizes concept definition and assumptions
- Prevents early bias
- Produces a foundation for later reasoning

---

### `prompts/layer2.txt`

**Purpose:** Present a clear position and support it with logic and stats.

**Prompt:**
```
Take a position on {topic}.

Provide:
- 3 arguments
- Cricket logic
- Statistical reasoning

Output: Position + Analysis
```

**Design Notes:**
- Forces a concrete stance
- Requires supporting evidence and reasoning
- Encourages statistical justification
- Converts context into opinionated analysis

---

### `prompts/layer3.txt`

**Purpose:** Challenge the previous layer by offering counterarguments.

**Prompt:**
```
Challenge the previous argument on {topic}.

Provide:
- Strong counterarguments
- Tactical cricket reasoning

Output: Balance
```

**Design Notes:**
- Adds counterweight to Layer 2
- Ensures balanced debate structure
- Prevents one-sided conclusions
- Encourages deeper tactical reasoning

---

### `prompts/layer4.txt`

**Purpose:** Critically evaluate both sides, identify weaknesses, missing variables, and bias.

**Prompt:**
```
Critically evaluate both sides of {topic}.

Provide:
- Weaknesses
- Missing variables
- Bias detection

Output: Implication + Analysis
```

**Optimization:** In `core/optimizer.py`, the prompt is replaced with a more concise version for Layer 4:
```
Critically evaluate both arguments on Strike Rate vs Batting Average in T20 cricket.

Return ONLY:
- 3 weaknesses
- 2 missing variables
- 1 bias

Be concise and analytical.
```

**Design Notes:**
- Uses prompt optimization to reduce token usage
- Focuses on critical evaluation rather than narrative
- Produces a cleaner and more efficient output
- Serves as the model’s reflective stage

---

### `prompts/layer5.txt`

**Purpose:** Synthesize all previous reasoning into the final conclusion and strategy.

**Prompt:**
```
Synthesize all reasoning on {topic}.

Provide:
- Final balanced conclusion
- When strike rate matters
- When average matters
- Strategic recommendation

Output: Benefit (Final Strategy)
```

**Design Notes:**
- Captures the benefit phase of SCIPAB
- Produces an actionable conclusion
- Reconciles earlier positions and counterarguments
- Emphasizes strategy and conditional insights

---

## Prompt Engineering Principles

The system follows several prompt engineering best practices:

- **Role definition:** The system message in `utils/openai_client.py` instructs the model to act as a cricket analytics AI expert.
- **Layered reasoning:** Breaking the problem into smaller tasks improves output quality and reduces hallucination.
- **Controlled output format:** Each prompt specifies expected output structure to improve consistency.
- **Explicit constraints:** Layer 1 explicitly forbids taking a position; Layer 4 restricts output items.
- **Targeted optimization:** Layer 4 is optimized separately to minimize token usage.
- **Fact grounding:** Each layer output is enriched with verified facts and sources.

---

## Model Selection Strategy

The engine chooses models by layer complexity to optimize cost and quality:

- **Layer 1, Layer 2, Layer 3:** `gpt-3.5-turbo`
  - Good for simpler context, position, and counterargument tasks
  - Lower cost

- **Layer 4, Layer 5:** `gpt-4o-mini`
  - Better for evaluation and synthesis
  - Higher reasoning quality where it matters most

This strategy balances cost with output quality and is reflected in telemetry.

---

## Fact Grounding and Verification

Each layer output is enriched with verified facts and a source. This is handled in `core/fact_checker.py`.

The current approach uses a curated fact database keyed by topic keywords. Example facts include:

- "Virat Kohli T20 Strike Rate: 137.07 (Source: ESPNcricinfo)"
- "IPL 2023: Top batsmen averaged 135+ strike rate in powerplay (Source: IPLT20.com)"
- "Babar Azam T20 Average: 48.5+ (Source: PCB Official)"

**Design Notes:**
- Prevents hallucinated statistics
- Keeps output grounded in known sources
- Makes the AI output more credible and verifiable

---

## Prompt Execution Flow

1. User enters topic in Streamlit UI.
2. `Sports_Debater.py` calls `run_debate(topic)`.
3. `core/engine.py` loads all prompt templates.
4. Prompts are formatted with the user topic.
5. Layer 4 prompt is optimized before execution.
6. All layers execute in parallel.
7. Each layer returns an enriched response plus telemetry.
8. Results are cached in session state.
9. The UI displays conclusion, layer dropdown output, and telemetry.

---

## Best Practices for Extending the Project

- **Add new topics:** Use the `{topic}` placeholder in prompt templates.
- **Add a new layer:** Create a new prompt file and update `core/engine.py` and `Sports_Debater.py` accordingly.
- **Improve grounding:** Enhance `core/fact_checker.py` with additional keywords and sources.
- **Refine prompt wording:** Keep each prompt focused and explicit.
- **Monitor telemetry:** Check token costs and latency to optimize models and prompts.

---

## Example Topic Use Case

**Topic:** "In T20, does a batter's strike rate matter more than batting average?"

**Layer 1 Output Expectation:**
- Define strike rate and batting average
- Explain T20 performance context
- State assumptions about match phases

**Layer 2 Output Expectation:**
- Argue for the importance of strike rate
- Use statistical reasoning relevant to T20
- Provide three supporting arguments

**Layer 3 Output Expectation:**
- Offer counterarguments for batting average
- Discuss stability and wicket preservation
- Balance the prior argument

**Layer 4 Output Expectation:**
- Identify weaknesses in both metrics
- Highlight missing variables like overs phase and pitch conditions
- Detect bias in the reasoning

**Layer 5 Output Expectation:**
- Synthesize into a final conclusion
- Explain when strike rate matters and when average matters
- Provide a strategic recommendation

---

## File Summary

- `Sports_Debater.py` — Streamlit UI and session logic
- `core/engine.py` — Prompt execution, parallelization, model selection
- `core/telemetry.py` — Metrics tracking and dashboard display
- `core/optimizer.py` — Layer 4 prompt optimization
- `core/fact_checker.py` — Fact grounding and source mapping
- `prompts/layer1.txt` — Situation + Complication
- `prompts/layer2.txt` — Position + Analysis
- `prompts/layer3.txt` — Balance
- `prompts/layer4.txt` — Implication + Analysis
- `prompts/layer5.txt` — Benefit / Final Strategy
- `utils/openai_client.py` — OpenAI API wrapper and cost calculations

---

## Notes

This prompt document is intended for developers, prompt engineers, and reviewers who want a complete view of the system’s reasoning design. It can also be used as a reference when extending the project or creating a video demo.
