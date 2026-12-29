"""The rejecting entry waits long enough to exceed the parent's working limits."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="fixture", types="str", choices=["reject", "accept"])
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::trial_entry", label="trial_entry")
    workflow.init_variables()
    workflow.init_subworkflows()

    if workflow.fixture == "reject":
        for _ in range(6):
            workflow.add_external_cmd(cmd="sleep 300", role="external/cli/execute", timeout=360)
    workflow.trial_entry.insert(display=True)
    return workflow.get_results()
