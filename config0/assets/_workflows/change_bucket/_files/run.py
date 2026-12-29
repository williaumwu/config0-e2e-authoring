"""Change an S3 bucket that another Run Workflow created (CON-278).

The workflow finds the bucket's row and runs the workflow that created the bucket
on the row's own Terraform state. Terraform then plans a change, not a new
bucket.
"""

import os

from config0_workflow_runtime import newWorkflow


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="bucket", types="str")
    workflow.parse.add_optional(key="versioning", default=True, types="bool")
    workflow.add_subworkflow("config0-hub:::aws_storage::aws_s3_bucket", label="aws_s3_bucket")
    workflow.init_variables()
    workflow.init_subworkflows()

    row = workflow.get_resource(name=workflow.bucket,
                                resource_type="cloud_storage",
                                provider="aws",
                                match={"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]},
                                must_exists=True,
                                must_be_one=True,
                                overlay_tfstate=False)[0]

    workflow.aws_s3_bucket.insert(arguments={
        "bucket": row["bucket"],
        "aws_default_region": row["aws_default_region"],
        "force_destroy": True,
        "versioning": workflow.versioning,
        "tfstate_key": row["tfstate_key"],
        "remote_stateful_bucket": row["remote_stateful_bucket"],
    })
    return workflow.get_results()
