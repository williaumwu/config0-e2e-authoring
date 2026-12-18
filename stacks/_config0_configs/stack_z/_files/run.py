"""Run the first trial. A later stack decides whether to try the second."""

from config0_stack_runtime import newStack


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="scan_sources", types="list")
    stack.parse.add_required(key="probe_hashes", types="list")
    stack.add_substack("williaumwu:::config0-e2e-authoring::input_stack", label="input_stack")
    stack.add_substack("williaumwu:::config0-e2e-authoring::retry_trial", label="retry_trial")
    stack.add_script("williaumwu:::config0-e2e-authoring::trial-check", label="check_trial")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()

    first, second = stack.scan_sources
    first_hash, second_hash = stack.probe_hashes
    scan = stack.add_jiffy_cli(
        role="repository/scan", order_type="repository-scan::api", pargs="repository scan",
        jkwargs={"inputted": {**first, "entry_name": "trial_entry", "run_store_key": ["scans", 1]}},
        human_description="Scan the first trial",
    )
    outer = stack.input_stack.insert(arguments={"scan_queue_id": scan["queue_id"]})
    stack.check_trial.run(retries=1, env_vars={
        "TRIAL_ROUND": "1", "TRIAL_INSERT": outer["queue_id"], "TRIAL_SCAN": scan["queue_id"],
        "TRIAL_COMMIT": first["commit_hash"], "TRIAL_HASH": first_hash,
    })
    stack.retry_trial.insert(arguments={"second_source": second, "second_hash": second_hash})
    return stack.get_results()
