import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Model pricing (per 1M tokens)
MODEL_PRICING = {
    "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 5.00, "output": 15.00}
}


def calculate_cost(model, input_tokens, output_tokens):
    """Calculate cost for a given model and token usage"""
    if model not in MODEL_PRICING:
        model = "gpt-4o-mini"  # Default fallback
    
    pricing = MODEL_PRICING[model]
    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    total_cost = input_cost + output_cost
    
    return round(total_cost, 6)


def call_llm(prompt, model="gpt-4o-mini"):
    """Call LLM with specified model"""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a cricket analytics AI expert."},
            {"role": "user", "content": prompt}
        ]
    )

    usage = {
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
        "total_tokens": response.usage.total_tokens,
        "model": model,
        "cost": calculate_cost(model, response.usage.prompt_tokens, response.usage.completion_tokens)
    }

    return response.choices[0].message.content, usage
