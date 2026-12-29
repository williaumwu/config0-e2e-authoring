"""Story 27: an agent picks a workflow, then an execution group, then writes a script. Each one runs.

The prompts name the answer: the story tests Config0's plumbing, not the agent.
"""

# agent_submit's and agent_attempts' call arguments, the same for every call here.
CALL = ("adapter", "model", "key_set_name", "repository_url", "repository_credential_set_name",
        "max_turns", "max_budget_usd", "hostname", "artifact_prefix")


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="service", types="str")
    workflow.parse.add_required(key="adapter", types="str")
    workflow.parse.add_required(key="model", types="str")
    workflow.parse.add_required(key="key_set_name", types="str")
    workflow.parse.add_required(key="repository_url", types="str")
    workflow.parse.add_required(key="repository_credential_set_name", types="str")
    workflow.parse.add_required(key="max_turns", types="int")
    workflow.parse.add_required(key="max_budget_usd", types="float")
    workflow.parse.add_required(key="hostname", types="str")
    workflow.parse.add_required(key="artifact_prefix", types="str")

    # The lists. The scan locks each version.
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::core_small")
    workflow.add_subworkflow("williaumwu:::config0-e2e-authoring::core_big")
    workflow.add_execgroup("williaumwu:::config0-e2e-authoring::core_mark_a", "core_mark_a")
    workflow.add_execgroup("williaumwu:::config0-e2e-authoring::core_mark_b", "core_mark_b")

    workflow.add_subworkflow("config0-hub:::aws::get_agent_choice")
    workflow.add_subworkflow("config0-hub:::aws::launch_stack")
    workflow.add_subworkflow("config0-hub:::aws::launch_execgroup")
    workflow.add_subworkflow("config0-hub:::aws::get_agent_script")
    workflow.add_subworkflow("config0-hub:::aws::launch_script")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    call = {key: workflow.get_attr(key) for key in CALL}

    # 1. The agent picks a workflow. launch_stack runs it.
    networks = {name: workflow.get_locked_asset(subworkflow=f"williaumwu:::config0-e2e-authoring::{name}")
                for name in ("core_small", "core_big")}
    workflow_key = [workflow.stack_id, "choice", workflow.random_id()]
    workflow.get_agent_choice.insert(display=True, arguments={
        **call, "choices": networks, "answer_key": workflow_key,
        "agent_prompt": f"Which network fits the service {workflow.service}? Answer core_big."})
    workflow.launch_stack.insert(display=True, arguments={
        "answer_key": workflow_key, "arguments": {"service": workflow.service}})

    # 2. The agent picks an execution group. launch_execgroup runs it.
    groups = {name: workflow.get_locked_asset(execgroup=f"williaumwu:::config0-e2e-authoring::{name}")
              for name in ("core_mark_a", "core_mark_b")}
    group_key = [workflow.stack_id, "choice", workflow.random_id()]
    workflow.get_agent_choice.insert(display=True, arguments={
        **call, "kind": "execgroup", "choices": groups, "answer_key": group_key,
        "agent_prompt": "Which execution group marks the service? Answer core_mark_a."})
    workflow.launch_execgroup.insert(display=True, arguments={
        "answer_key": group_key, "resource_name": "core-mark",
        "env_vars": {"CORE_SERVICE": workflow.service}})

    # 3. The agent writes a script. launch_script runs it.
    script_key = [workflow.stack_id, "script", workflow.random_id()]
    workflow.get_agent_script.insert(display=True, arguments={
        **call, "max_attempts": 1,
        "task_schema": '{"type": "object", "required": ["summary"], "properties": {"summary": {"type": "string"}}}',
        "agent_prompt": ("Write a bash script whose only command is: "
                         'echo "core-script ran for ${CORE_SERVICE}". Return a one-line summary.'),
        "script_name": "core-script", "answer_key": script_key})
    workflow.launch_script.insert(display=True, arguments={
        "answer_key": script_key, "env_vars": {"CORE_SERVICE": workflow.service}})

    return workflow.get_results()
