import os

def load_template(template_name):

    template_path = f"templates/{template_name}.txt"

    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template not found: {template_name}")

    with open(template_path, "r", encoding="utf-8") as file:
        return file.read()