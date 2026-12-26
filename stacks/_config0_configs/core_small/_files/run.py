"""A small network, for the story. One command that names this stack."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="service", types="str")
    stack.init_variables()
    stack.add_external_cmd(cmd=f"echo core_small ran for {stack.service}", display=True,
                           human_description="core_small runs")
    return stack.get_results()
