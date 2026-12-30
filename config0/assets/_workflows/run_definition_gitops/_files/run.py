"""Wait for the person's gated Replay before asking for drift on the same run_definition."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="gitops_run_definition_id", types="str")
    workflow.add_subworkflow("config0-hub:::aws::run_definition_wait", label="run_definition_order")
    workflow.init_variables()
    workflow.init_subworkflows()

    for action, seconds in (("replay", 3600), ("drift", 420)):
        workflow.run_definition_order.insert(arguments={
            "run_definition_action": action, "run_definition_path": ["gitops"], "run_definition_wait_seconds": seconds,
            "run_definition_request": {"run_definition_id": workflow.gitops_run_definition_id},
        })
    return workflow.get_results()
