"""A big network, for the story. One command that names this workflow."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="service", types="str")
    workflow.init_variables()
    workflow.add_external_cmd(cmd=f"echo core_big ran for {workflow.service}", display=True,
                              human_description="core_big runs")
    return workflow.get_results()
