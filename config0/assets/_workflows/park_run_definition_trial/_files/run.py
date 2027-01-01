"""Wait for the rejecting trial before deciding whether to start the next one."""

import base64


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 900
    workflow.parse.add_required(key="trial_names", types="list")
    workflow.parse.add_required(key="project", types="str")
    workflow.parse.add_required(key="trial_yamls", types="list")
    workflow.parse.add_required(key="run_definition_wait_seconds", types="int")
    workflow.add_script("williaumwu:::config0-e2e-authoring::check-park-trial", label="check_trial")
    workflow.add_subworkflow("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::retry_park_trial", label="retry_trial")
    workflow.init_variables()
    workflow.init_scripts()
    workflow.init_subworkflows()

    first, second = workflow.trial_names
    reject, accept = workflow.trial_yamls
    workflow.check_trial.run(retries=1, env_vars={"CHECK_POINT": "before"})
    workflow.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 1], "park_while_waiting": True,
        "run_definition_wait_seconds": workflow.run_definition_wait_seconds,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": first,
                            "yml_content": base64.b64decode(reject, validate=True).decode(),
                            "kind": "trial", "project": workflow.project},
    })
    workflow.check_trial.run(retries=1, env_vars={"CHECK_POINT": "after_first"})
    workflow.retry_trial.insert(arguments={"trial_name": second, "trial_yaml": accept, "project": workflow.project,
                                        "run_definition_wait_seconds": workflow.run_definition_wait_seconds})
    workflow.check_trial.run(retries=1, env_vars={"CHECK_POINT": "after_second"})
    return workflow.get_results()
