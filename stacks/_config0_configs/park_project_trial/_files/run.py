"""Wait for the rejecting trial before deciding whether to start the next one."""

import base64


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_optional(key="run_timeout", types="int", default=900)
    stack.parse.add_required(key="trial_names", types="list")
    stack.parse.add_required(key="family", types="str")
    stack.parse.add_required(key="trial_yamls", types="list")
    stack.parse.add_required(key="project_wait_seconds", types="int")
    stack.add_script("williaumwu:::config0-e2e-authoring::check-park-trial", label="check_trial")
    stack.add_substack("config0-hub:::aws::project_wait", label="project_order")
    stack.add_substack("williaumwu:::config0-e2e-authoring::retry_park_trial", label="retry_trial")
    stack.init_variables()
    stack.init_scripts()
    stack.init_substacks()

    first, second = stack.trial_names
    reject, accept = stack.trial_yamls
    stack.check_trial.run(retries=1, env_vars={"CHECK_POINT": "before"})
    stack.project_order.insert(arguments={
        "project_action": "add", "project_path": ["projects", 1], "park_while_waiting": True,
        "project_wait_seconds": stack.project_wait_seconds,
        "project_request": {"owner": "williaumwu", "project_name": first,
                            "yml_content": base64.b64decode(reject, validate=True).decode(),
                            "kind": "trial", "family": stack.family},
    })
    stack.check_trial.run(retries=1, env_vars={"CHECK_POINT": "after_first"})
    stack.retry_trial.insert(arguments={"trial_name": second, "trial_yaml": accept, "family": stack.family,
                                        "project_wait_seconds": stack.project_wait_seconds})
    stack.check_trial.run(retries=1, env_vars={"CHECK_POINT": "after_second"})
    return stack.get_results()
