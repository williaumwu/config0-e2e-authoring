"""Scan inside this run_definition. Its input stack consumes this run's scan only."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="trial_sources", types="list")
    stack.parse.add_required(key="second_commit", types="str")
    stack.parse.add_required(key="fixture", types="str", choices=["reject", "accept"])
    stack.add_substack("williaumwu:::config0-e2e-authoring::input_stack", label="input_stack")
    stack.init_variables()
    stack.init_substacks()
    first, branch = stack.trial_sources
    source = first if stack.fixture == "reject" else {**branch, "commit_hash": stack.second_commit}
    scan = stack.add_scan_order(
        repo_owner=source["repo_owner"], repo_name=source["repo_name"],
        branch=source["repo_branch"], commit=source["commit_hash"], run_store_key=["scan"],
        human_description="Scan the selected trial commit",
    )
    stack.input_stack.insert(arguments={"scan_queue_id": scan["queue_id"]})
    return stack.get_results()
