"""Wait for the person's gated Replay before asking for drift on the same run_definition."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="gitops_run_definition_id", types="str")
    stack.add_substack("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    stack.init_variables()
    stack.init_substacks()

    for action, seconds in (("replay", 3600), ("drift", 420)):
        stack.run_definition_order.insert(arguments={
            "run_definition_action": action, "run_definition_path": ["gitops"], "run_definition_wait_seconds": seconds,
            "run_definition_request": {"run_definition_id": stack.gitops_run_definition_id},
        })
    return stack.get_results()
