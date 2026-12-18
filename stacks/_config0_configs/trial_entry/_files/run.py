"""The probe is required. A rejection ends this trial run."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.add_script("williaumwu:::config0-e2e-authoring::trial-probe", label="probe")
    stack.init_variables()
    stack.init_scripts()
    stack.probe.run(retries=1)
    return stack.get_results()
