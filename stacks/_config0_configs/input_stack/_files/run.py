"""The scan supplies only the version of this one declared substack."""

from config0_stack_runtime import newStack


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="scan_queue_id", types="str")
    stack.add_substack("williaumwu:::config0-e2e-authoring::trial_entry", label="candidate")
    stack.init_variables()
    stack.init_substacks()
    order = stack.candidate.insert()
    order["scan_queue_id"] = stack.scan_queue_id
    return stack.get_results()
