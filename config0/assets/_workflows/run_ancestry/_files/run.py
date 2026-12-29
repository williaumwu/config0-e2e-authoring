"""Story 26.A. Launch two siblings before waiting and let B launch C."""

import hashlib
import json
import time

import yaml


def add_requests(node, suffix, ancestry_fqn):
    children = {"A": ("B", "D"), "B": ("C",), "C": (), "D": ()}
    requests = {}
    for child in children[node]:
        config = {
            "global": {"arguments": {"aws_default_region": "ap-northeast-1"}},
            "workflows": {
                "ancestry": {
                    "workflow": ancestry_fqn,
                    "run_timeout": 900 if children[child] else 3600,
                    "arguments": {"node": child, "suffix": suffix, "ancestry_fqn": ancestry_fqn},
                },
            },
        }
        if children[child]:
            config["global"]["metadata"] = {"workflow": {"category": "ai"}}
        requests[child] = {
            "owner": "williaumwu",
            "run_definition_name": f"run-ancestry-{child.lower()}-{suffix}",
            "yml_content": yaml.safe_dump(config, sort_keys=False),
        }
    return requests


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="node", types="str", choices=["A", "B", "C", "D"])
    workflow.parse.add_required(key="suffix", types="str")
    workflow.parse.add_required(key="ancestry_fqn", types="str")
    workflow.add_script("config0-hub:::aws::add-run-definition", label="start_child")
    workflow.init_variables()
    workflow.init_scripts()

    # Compare against the returned IDs outside the run, without retaining the path.
    ancestors = json.dumps(workflow.get_ancestor_run_ids(), separators=(",", ":"))
    workflow.run_store.set(["proof"], hashlib.sha256(ancestors.encode()).hexdigest())
    requests = add_requests(workflow.node, workflow.suffix, workflow.ancestry_fqn)
    if not requests:
        if workflow.node == "C":
            # One of story 26's sleep orders keeps B open while the runner observes A.
            workflow.add_external_cmd(cmd="sleep 300", role="external/cli/execute", timeout=360)
        else:
            workflow.add_external_cmd(cmd="echo ok", role="external/cli/execute")
        return workflow.get_results()

    deadline = int(time.time()) + 3600
    if len(requests) > 1:
        workflow.set_parallel()
    for child, request in requests.items():
        workflow.start_child.run(
            display=True, retries=1, timeout=600, human_description=f"Add {child}",
            env_vars={
                "RUN_DEFINITION_PATH": json.dumps(["run_definitions", child]),
                "RUN_DEFINITION_DEADLINE": str(deadline),
                "RUN_DEFINITION_REQUEST": json.dumps(request),
            },
        )
    if len(requests) > 1:
        workflow.unset_parallel()
    for child in requests:
        workflow.add_run_wait_order(
            run_definition_path=["run_definitions", child],
            run_definition_deadline=deadline,
            human_description=f"Wait for {child}",
        )
    return workflow.get_results()
