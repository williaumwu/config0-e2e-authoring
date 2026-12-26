"""Only the probe may fail. The caller checks the result after this subtree settles."""

from config0_stack_runtime import newStack


def run(stackargs):
    stack = newStack(stackargs)
    stack.add_script("williaumwu:::config0-e2e-authoring::trial-probe", label="probe")
    stack.init_variables()
    stack.init_scripts()
    probe = stack.probe.run(retries=1)
    probe["must_succeed"] = False
    return stack.get_results()
