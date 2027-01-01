"""One run directs a failing trial, its rerun, a removal and a kept add."""

import base64
import time


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="trial_name", types="str")
    workflow.parse.add_required(key="kept_name", types="str")
    workflow.parse.add_required(key="project", types="str")
    workflow.parse.add_required(key="trial_yaml", types="str")
    workflow.parse.add_required(key="kept_yaml", types="str")
    workflow.parse.add_required(key="probe_hashes", types="list")
    workflow.parse.add_required(key="commits", types="list")
    workflow.add_subworkflow("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::retry_trial", label="retry_trial")
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::keep_run_definition", label="keep_run_definition")
    workflow.add_script("williaumwu:::config0-e2e-authoring::check-run-definition", label="check_trial")
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.init_scripts()

    first, second = workflow.commits
    reject, accept = workflow.probe_hashes
    workflow.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 1], "run_definition_wait_seconds": 900,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": workflow.trial_name,
                            "yml_content": base64.b64decode(workflow.trial_yaml, validate=True).decode(),
                            "kind": "trial", "project": workflow.project},
    })
    workflow.check_trial.run(retries=1, env_vars={"CHECK_NUMBER": "1", "CHECK_COMMIT": first, "CHECK_HASH": reject})
    # The fixture driver, not Z, uses the person's Rerun button. Allow a wait longer than one consumer.
    deadline = str(int(time.time()) + 1800)
    for index in range(3):
        workflow.check_trial.run(retries=1, timeout=600, env_vars={"RERUN_DEADLINE": deadline, "PASS": str(index)})
    workflow.retry_trial.insert(arguments={"check_commit": second, "check_hash": accept})
    workflow.run_definition_order.insert(arguments={"run_definition_action": "remove", "run_definition_path": ["run_definitions", 1],
                                          "run_definition_wait_seconds": 900})
    workflow.keep_run_definition.insert(arguments={"kept_name": workflow.kept_name, "kept_yaml": workflow.kept_yaml,
                                         "project": workflow.project,
                                         "check_commit": second, "check_hash": accept})
    return workflow.get_results()
