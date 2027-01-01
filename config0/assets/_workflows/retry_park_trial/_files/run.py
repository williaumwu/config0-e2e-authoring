"""Only a saved failure of the first trial permits the second add."""

import base64


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="trial_name", types="str")
    workflow.parse.add_required(key="trial_yaml", types="str")
    workflow.parse.add_required(key="project", types="str")
    workflow.parse.add_required(key="run_definition_wait_seconds", types="int")
    workflow.add_subworkflow("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    workflow.init_variables()
    workflow.init_subworkflows()

    answer = workflow.run_store.get(["run_definitions", 1, "status"])
    if not answer or answer["status"] != "failed":
        raise ValueError("Expected the first trial to fail before adding the second run_definition")
    workflow.run_store.set(["checks", 1], answer)
    workflow.run_definition_order.insert(arguments={
        "run_definition_action": "add", "run_definition_path": ["run_definitions", 2], "park_while_waiting": True,
        "run_definition_wait_seconds": workflow.run_definition_wait_seconds,
        "run_definition_request": {"owner": "williaumwu", "run_definition_name": workflow.trial_name,
                            "yml_content": base64.b64decode(workflow.trial_yaml, validate=True).decode(),
                            "kind": "trial", "project": workflow.project},
    })
    return workflow.get_results()
