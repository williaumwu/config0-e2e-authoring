"""Scan inside this run_definition. Its input workflow consumes this run's scan only."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="trial_sources", types="list")
    workflow.parse.add_required(key="second_commit", types="str")
    workflow.parse.add_required(key="fixture", types="str", choices=["reject", "accept"])
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::input_stack", label="input_stack")
    workflow.init_variables()
    workflow.init_subworkflows()
    first, branch = workflow.trial_sources
    source = first if workflow.fixture == "reject" else {**branch, "commit_hash": workflow.second_commit}
    scan = workflow.add_scan_order(
        repo_owner=source["repo_owner"], repo_name=source["repo_name"],
        branch=source["repo_branch"], commit=source["commit_hash"], run_store_key=["scan"],
        human_description="Scan the selected trial commit",
    )
    workflow.input_stack.insert(arguments={"scan_queue_id": scan["queue_id"]})
    return workflow.get_results()
