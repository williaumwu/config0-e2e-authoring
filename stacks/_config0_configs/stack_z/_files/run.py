"""One run directs a failing trial, its rerun, a removal and a kept add."""

import base64
import time


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="trial_name", types="str")
    stack.parse.add_required(key="kept_name", types="str")
    stack.parse.add_required(key="family", types="str")
    stack.parse.add_required(key="trial_yaml", types="str")
    stack.parse.add_required(key="kept_yaml", types="str")
    stack.parse.add_required(key="probe_hashes", types="list")
    stack.parse.add_required(key="commits", types="list")
    stack.add_substack("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    stack.add_substack("williaumwu:::config0-e2e-authoring::retry_trial", label="retry_trial")
    stack.add_substack("williaumwu:::config0-e2e-authoring::keep_run_definition", label="keep_run_definition")
    stack.add_script("williaumwu:::config0-e2e-authoring::check-run-definition", label="check_trial")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()

    first, second = stack.commits
    reject, accept = stack.probe_hashes
    stack.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 1], "run_definition_wait_seconds": 900,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": stack.trial_name,
                            "yml_content": base64.b64decode(stack.trial_yaml, validate=True).decode(),
                            "kind": "trial", "family": stack.family},
    })
    stack.check_trial.run(retries=1, env_vars={"CHECK_NUMBER": "1", "CHECK_COMMIT": first, "CHECK_HASH": reject})
    # The fixture driver, not Z, uses the person's Rerun button. Allow a wait longer than one consumer.
    deadline = str(int(time.time()) + 1800)
    for index in range(3):
        stack.check_trial.run(retries=1, timeout=600, env_vars={"RERUN_DEADLINE": deadline, "PASS": str(index)})
    stack.retry_trial.insert(arguments={"check_commit": second, "check_hash": accept})
    stack.run_definition_order.insert(arguments={"run_definition_action": "remove", "run_definition_path": ["run_definitions", 1],
                                          "run_definition_wait_seconds": 900})
    stack.keep_run_definition.insert(arguments={"kept_name": stack.kept_name, "kept_yaml": stack.kept_yaml,
                                         "family": stack.family,
                                         "check_commit": second, "check_hash": accept})
    return stack.get_results()
