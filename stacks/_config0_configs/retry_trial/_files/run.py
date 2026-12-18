"""This stack runs after the first checker has written its result."""

from config0_stack_runtime import newStack


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="second_source", types="dict")
    stack.parse.add_required(key="second_hash", types="str")
    stack.add_substack("williaumwu:::config0-e2e-authoring::input_stack", label="input_stack")
    stack.add_script("williaumwu:::config0-e2e-authoring::trial-check", label="check_trial")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()

    first = stack.run_store.get(["checks", 1])
    if not first or first["status"] not in {"passed", "failed"}:
        raise ValueError("missing first trial result")
    if first["status"] == "passed":
        return stack.get_results()
    scan = stack.add_jiffy_cli(
        role="repository/scan", order_type="repository-scan::api", pargs="repository scan",
        jkwargs={"inputted": {**stack.second_source, "entry_name": "trial_entry", "run_store_key": ["scans", 2]}},
        human_description="Scan the second trial",
    )
    outer = stack.input_stack.insert(arguments={"scan_queue_id": scan["queue_id"]})
    stack.check_trial.run(retries=1, env_vars={
        "TRIAL_ROUND": "2", "TRIAL_INSERT": outer["queue_id"], "TRIAL_SCAN": scan["queue_id"],
        "TRIAL_COMMIT": stack.second_source["commit_hash"], "TRIAL_HASH": stack.second_hash,
    })
    return stack.get_results()
