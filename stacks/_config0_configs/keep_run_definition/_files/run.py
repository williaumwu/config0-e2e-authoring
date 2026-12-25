"""The kept run_definition is a new add after confirmed removal."""

import base64


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="kept_name", types="str")
    stack.parse.add_required(key="kept_yaml", types="str")
    stack.parse.add_required(key="family", types="str")
    stack.parse.add_required(key="check_commit", types="str")
    stack.parse.add_required(key="check_hash", types="str")
    stack.add_substack("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    stack.add_script("williaumwu:::config0-e2e-authoring::check-run-definition", label="check_kept")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()
    second = stack.run_store.get(["checks", 2])
    removal = stack.run_store.get(["run_definitions", 1, "remove"])
    if (second["status"] != "passed" or removal["run_definition_status"] != "deleted"
            or removal["run_definition_id"] != second["run_definition_id"]):
        raise ValueError("The second run must pass and the trial must be deleted")
    stack.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 3], "run_definition_wait_seconds": 900,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": stack.kept_name,
                            "yml_content": base64.b64decode(stack.kept_yaml, validate=True).decode(),
                            "kind": "kept", "family": stack.family},
    })
    stack.check_kept.run(retries=1, env_vars={"CHECK_NUMBER": "3", "CHECK_COMMIT": stack.check_commit,
                                            "CHECK_HASH": stack.check_hash})
    return stack.get_results()
