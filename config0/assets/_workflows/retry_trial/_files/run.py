"""Read the second run on the same card before removing anything."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="check_commit", types="str")
    workflow.parse.add_required(key="check_hash", types="str")
    workflow.add_subworkflow("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    workflow.add_script("williaumwu:::config0-e2e-authoring::check-run-definition", label="check_trial")
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.init_scripts()
    first = workflow.run_store.get(["checks", 1])
    rerun = workflow.run_store.get("rerun")
    if (first["status"] != "failed" or first["run_definition_id"] != rerun["run_definition_id"]
            or first["run_id"] == rerun["run_id"]):
        raise ValueError("Expected a second run of the failed trial")
    workflow.run_definition_order.insert(arguments={"run_definition_action": "status", "run_definition_path": ["run_definitions", 2],
                                          "run_definition_wait_seconds": 900, "run_definition_request": rerun})
    workflow.check_trial.run(retries=1, env_vars={"CHECK_NUMBER": "2", "CHECK_COMMIT": workflow.check_commit,
                                             "CHECK_HASH": workflow.check_hash})
    return workflow.get_results()
