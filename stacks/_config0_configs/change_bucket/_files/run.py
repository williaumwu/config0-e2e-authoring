"""Change an S3 bucket that another Run Workflow created (CON-278).

The stack finds the bucket's row and runs the stack that created the bucket
on the row's own Terraform state. Terraform then plans a change, not a new
bucket.
"""

import os

from config0_stack_runtime import newStack


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="bucket", types="str")
    stack.parse.add_optional(key="versioning", default=True, types="bool")
    stack.add_substack("config0-hub:::aws_storage::aws_s3_bucket", label="aws_s3_bucket")
    stack.init_variables()
    stack.init_substacks()

    row = stack.get_resource(name=stack.bucket,
                             resource_type="cloud_storage",
                             provider="aws",
                             match={"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]},
                             must_exists=True,
                             must_be_one=True,
                             overlay_tfstate=False)[0]

    stack.aws_s3_bucket.insert(arguments={
        "bucket": row["bucket"],
        "aws_default_region": row["aws_default_region"],
        "force_destroy": True,
        "versioning": stack.versioning,
        "tfstate_key": row["tfstate_key"],
        "remote_stateful_bucket": row["remote_stateful_bucket"],
    })
    return stack.get_results()
