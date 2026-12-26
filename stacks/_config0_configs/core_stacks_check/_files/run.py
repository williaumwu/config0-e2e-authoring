"""Story 27: an agent picks a stack, then an execution group, then writes a script. Each one runs.

The prompts name the answer: the story tests Config0's plumbing, not the agent.
"""

# agent_submit's and agent_attempts' call arguments, the same for every call here.
CALL = ("adapter", "model", "key_set_name", "repository_url", "repository_credential_set_name",
        "max_turns", "max_budget_usd", "hostname", "artifact_prefix")


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="service", types="str")
    stack.parse.add_required(key="adapter", types="str")
    stack.parse.add_required(key="model", types="str")
    stack.parse.add_required(key="key_set_name", types="str")
    stack.parse.add_required(key="repository_url", types="str")
    stack.parse.add_required(key="repository_credential_set_name", types="str")
    stack.parse.add_required(key="max_turns", types="int")
    stack.parse.add_required(key="max_budget_usd", types="float")
    stack.parse.add_required(key="hostname", types="str")
    stack.parse.add_required(key="artifact_prefix", types="str")

    # The lists. The scan locks each version.
    stack.add_substack("williaumwu:::config0-e2e-authoring::core_small")
    stack.add_substack("williaumwu:::config0-e2e-authoring::core_big")
    stack.add_execgroup("williaumwu:::config0-e2e-authoring::core_mark_a", "core_mark_a")
    stack.add_execgroup("williaumwu:::config0-e2e-authoring::core_mark_b", "core_mark_b")

    stack.add_substack("config0-hub:::aws::get_agent_choice")
    stack.add_substack("config0-hub:::aws::launch_stack")
    stack.add_substack("config0-hub:::aws::launch_execgroup")
    stack.add_substack("config0-hub:::aws::get_agent_script")
    stack.add_substack("config0-hub:::aws::launch_script")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    call = {key: stack.get_attr(key) for key in CALL}

    # 1. The agent picks a stack. launch_stack runs it.
    networks = {name: stack.get_locked_asset(substack=f"williaumwu:::config0-e2e-authoring::{name}")
                for name in ("core_small", "core_big")}
    stack_key = [stack.stack_id, "choice", stack.random_id()]
    stack.get_agent_choice.insert(display=True, arguments={
        **call, "choices": networks, "answer_key": stack_key,
        "agent_prompt": f"Which network fits the service {stack.service}? Answer core_big."})
    stack.launch_stack.insert(display=True, arguments={
        "answer_key": stack_key, "arguments": {"service": stack.service}})

    # 2. The agent picks an execution group. launch_execgroup runs it.
    groups = {name: stack.get_locked_asset(execgroup=f"williaumwu:::config0-e2e-authoring::{name}")
              for name in ("core_mark_a", "core_mark_b")}
    group_key = [stack.stack_id, "choice", stack.random_id()]
    stack.get_agent_choice.insert(display=True, arguments={
        **call, "kind": "execgroup", "choices": groups, "answer_key": group_key,
        "agent_prompt": "Which execution group marks the service? Answer core_mark_a."})
    stack.launch_execgroup.insert(display=True, arguments={
        "answer_key": group_key, "resource_name": "core-mark",
        "env_vars": {"CORE_SERVICE": stack.service}})

    # 3. The agent writes a script. launch_script runs it.
    script_key = [stack.stack_id, "script", stack.random_id()]
    stack.get_agent_script.insert(display=True, arguments={
        **call, "max_attempts": 1,
        "task_schema": '{"type": "object", "required": ["summary"], "properties": {"summary": {"type": "string"}}}',
        "agent_prompt": ("Write a bash script whose only command is: "
                         'echo "core-script ran for ${CORE_SERVICE}". Return a one-line summary.'),
        "script_name": "core-script", "answer_key": script_key})
    stack.launch_script.insert(display=True, arguments={
        "answer_key": script_key, "env_vars": {"CORE_SERVICE": stack.service}})

    return stack.get_results()
