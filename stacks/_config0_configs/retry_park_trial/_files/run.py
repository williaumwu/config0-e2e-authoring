"""Only a saved failure of the first trial permits the second add."""

import base64


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="trial_name", types="str")
    stack.parse.add_required(key="trial_yaml", types="str")
    stack.parse.add_required(key="family", types="str")
    stack.parse.add_required(key="project_wait_seconds", types="int")
    stack.add_substack("config0-hub:::aws::project_wait", label="project_order")
    stack.init_variables()
    stack.init_substacks()

    answer = stack.run_store.get(["projects", 1, "status"])
    if not answer or answer["status"] != "failed":
        raise ValueError("Expected the first trial to fail before adding the second project")
    stack.run_store.set(["checks", 1], answer)
    stack.project_order.insert(arguments={
        "project_action": "add", "project_path": ["projects", 2], "park_while_waiting": True,
        "project_wait_seconds": stack.project_wait_seconds,
        "project_request": {"owner": "williaumwu", "project_name": stack.trial_name,
                            "yml_content": base64.b64decode(stack.trial_yaml, validate=True).decode(),
                            "kind": "trial", "family": stack.family},
    })
    return stack.get_results()
