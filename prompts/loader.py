def load_prompt(filename):
    with open(f"prompts/{filename}", "r") as f:
        return f.read()
