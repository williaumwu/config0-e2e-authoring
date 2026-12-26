"""The rejecting entry waits long enough to exceed the parent's working limits."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="fixture", types="str", choices=["reject", "accept"])
    stack.add_substack("williaumwu:::config0-e2e-authoring::trial_entry", label="trial_entry")
    stack.init_variables()
    stack.init_substacks()

    if stack.fixture == "reject":
        for _ in range(6):
            stack.add_external_cmd(cmd="sleep 300", role="external/cli/execute", timeout=360)
    stack.trial_entry.insert(display=True)
    return stack.get_results()
