"""Read the second run on the same card before removing anything."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="check_commit", types="str")
    stack.parse.add_required(key="check_hash", types="str")
    stack.add_substack("config0-hub:::aws::project_wait", label="project_order")
    stack.add_script("williaumwu:::config0-e2e-authoring::check-project", label="check_trial")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()
    first = stack.run_store.get(["checks", 1])
    rerun = stack.run_store.get("rerun")
    if (first["status"] != "failed" or first["project_id"] != rerun["project_id"]
            or first["run_id"] == rerun["run_id"]):
        raise ValueError("Expected a second run of the failed trial")
    stack.project_order.insert(arguments={"project_action": "status", "project_path": ["projects", 2],
                                          "project_wait_seconds": 900, "project_request": rerun})
    stack.check_trial.run(retries=1, env_vars={"CHECK_NUMBER": "2", "CHECK_COMMIT": stack.check_commit,
                                             "CHECK_HASH": stack.check_hash})
    return stack.get_results()
