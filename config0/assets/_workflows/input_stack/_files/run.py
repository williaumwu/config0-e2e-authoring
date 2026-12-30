"""The scan supplies only the version of this one declared subworkflow."""

from config0_workflow_runtime import newWorkflow


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="scan_queue_id", types="str")
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::trial_entry", label="candidate")
    workflow.init_variables()
    workflow.init_subworkflows()
    order = workflow.candidate.insert()
    order["scan_queue_id"] = workflow.scan_queue_id
    return workflow.get_results()
