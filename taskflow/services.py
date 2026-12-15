def execute_task(task_type: str, input_text: str):
    if task_type == "uppercase":
        return input_text.upper()
    if task_type == "count":
        return {"characters": len(input_text), "words": len(input_text.split())}
    raise ValueError(f"Unsupported task type: {task_type}")
