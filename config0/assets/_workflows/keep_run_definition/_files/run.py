"""The kept run_definition is a new add after confirmed removal."""

import base64


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="kept_name", types="str")
    workflow.parse.add_required(key="kept_yaml", types="str")
    workflow.parse.add_required(key="project", types="str")
    workflow.parse.add_required(key="check_commit", types="str")
    workflow.parse.add_required(key="check_hash", types="str")
    workflow.add_subworkflow("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    workflow.add_script("williaumwu:::config0-e2e-authoring::check-run-definition", label="check_kept")
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.init_scripts()
    second = workflow.run_store.get(["checks", 2])
    removal = workflow.run_store.get(["run_definitions", 1, "remove"])
    if (second["status"] != "passed" or removal["run_definition_status"] != "deleted"
            or removal["run_definition_id"] != second["run_definition_id"]):
        raise ValueError("The second run must pass and the trial must be deleted")
    workflow.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 3], "run_definition_wait_seconds": 900,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": workflow.kept_name,
                            "yml_content": base64.b64decode(workflow.kept_yaml, validate=True).decode(),
                            "kind": "kept", "project": workflow.project},
    })
    workflow.check_kept.run(retries=1, env_vars={"CHECK_NUMBER": "3", "CHECK_COMMIT": workflow.check_commit,
                                            "CHECK_HASH": workflow.check_hash})
    return workflow.get_results()
