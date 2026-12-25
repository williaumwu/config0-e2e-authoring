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
    stack.add_substack("config0-hub:::aws::project_wait", label="project_order")
    stack.add_substack("williaumwu:::config0-e2e-authoring::retry_trial", label="retry_trial")
    stack.add_substack("williaumwu:::config0-e2e-authoring::keep_project", label="keep_project")
    stack.add_script("williaumwu:::config0-e2e-authoring::check-project", label="check_trial")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()

    first, second = stack.commits
    reject, accept = stack.probe_hashes
    stack.project_order.insert(arguments={
        "project_action": "add", "project_path": ["projects", 1], "project_wait_seconds": 900,
        "project_request": {"owner": "williaumwu", "project_name": stack.trial_name,
                            "yml_content": base64.b64decode(stack.trial_yaml, validate=True).decode(),
                            "kind": "trial", "family": stack.family},
    })
    stack.check_trial.run(retries=1, env_vars={"CHECK_NUMBER": "1", "CHECK_COMMIT": first, "CHECK_HASH": reject})
    # The fixture driver, not Z, uses the person's Rerun button. Allow a wait longer than one consumer.
    deadline = str(int(time.time()) + 1800)
    for index in range(3):
        stack.check_trial.run(retries=1, timeout=600, env_vars={"RERUN_DEADLINE": deadline, "PASS": str(index)})
    stack.retry_trial.insert(arguments={"check_commit": second, "check_hash": accept})
    stack.project_order.insert(arguments={"project_action": "remove", "project_path": ["projects", 1],
                                          "project_wait_seconds": 900})
    stack.keep_project.insert(arguments={"kept_name": stack.kept_name, "kept_yaml": stack.kept_yaml,
                                         "family": stack.family,
                                         "check_commit": second, "check_hash": accept})
    return stack.get_results()
