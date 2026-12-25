"""The kept project is a new add after confirmed removal."""

import base64


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="kept_name", types="str")
    stack.parse.add_required(key="kept_yaml", types="str")
    stack.parse.add_required(key="family", types="str")
    stack.parse.add_required(key="check_commit", types="str")
    stack.parse.add_required(key="check_hash", types="str")
    stack.add_substack("config0-hub:::aws::project_wait", label="project_order")
    stack.add_script("williaumwu:::config0-e2e-authoring::check-project", label="check_kept")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()
    second = stack.run_store.get(["checks", 2])
    removal = stack.run_store.get(["projects", 1, "remove"])
    if (second["status"] != "passed" or removal["project_status"] != "deleted"
            or removal["project_id"] != second["project_id"]):
        raise ValueError("The second run must pass and the trial must be deleted")
    stack.project_order.insert(arguments={
        "project_action": "add", "project_path": ["projects", 3], "project_wait_seconds": 900,
        "project_request": {"owner": "williaumwu", "project_name": stack.kept_name,
                            "yml_content": base64.b64decode(stack.kept_yaml, validate=True).decode(),
                            "kind": "kept", "family": stack.family},
    })
    stack.check_kept.run(retries=1, env_vars={"CHECK_NUMBER": "3", "CHECK_COMMIT": stack.check_commit,
                                            "CHECK_HASH": stack.check_hash})
    return stack.get_results()
