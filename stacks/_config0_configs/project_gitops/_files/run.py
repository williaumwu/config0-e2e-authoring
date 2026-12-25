"""Wait for the person's gated Replay before asking for drift on the same project."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="gitops_project_id", types="str")
    stack.add_substack("config0-hub:::aws::project_wait", label="project_order")
    stack.init_variables()
    stack.init_substacks()

    for action, seconds in (("replay", 3600), ("drift", 420)):
        stack.project_order.insert(arguments={
            "project_action": action, "project_path": ["gitops"], "project_wait_seconds": seconds,
            "project_request": {"project_id": stack.gitops_project_id},
        })
    return stack.get_results()
