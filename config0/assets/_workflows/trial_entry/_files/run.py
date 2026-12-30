"""The probe is required. A rejection ends this trial run."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.add_script("williaumwu:::config0-e2e-authoring::trial-probe", label="probe")
    workflow.init_variables()
    workflow.init_scripts()
    workflow.probe.run(retries=1)
    return workflow.get_results()
