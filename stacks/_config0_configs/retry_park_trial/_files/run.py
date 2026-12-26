"""Only a saved failure of the first trial permits the second add."""

import base64


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="trial_name", types="str")
    stack.parse.add_required(key="trial_yaml", types="str")
    stack.parse.add_required(key="family", types="str")
    stack.parse.add_required(key="run_definition_wait_seconds", types="int")
    stack.add_substack("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    stack.init_variables()
    stack.init_substacks()

    answer = stack.run_store.get(["run_definitions", 1, "status"])
    if not answer or answer["status"] != "failed":
        raise ValueError("Expected the first trial to fail before adding the second run_definition")
    stack.run_store.set(["checks", 1], answer)
    stack.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 2], "park_while_waiting": True,
        "run_definition_wait_seconds": stack.run_definition_wait_seconds,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": stack.trial_name,
                            "yml_content": base64.b64decode(stack.trial_yaml, validate=True).decode(),
                            "kind": "trial", "family": stack.family},
    })
    return stack.get_results()
