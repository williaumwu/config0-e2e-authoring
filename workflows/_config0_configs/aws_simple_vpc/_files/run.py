"""
# Copyright (C) 2025 Gary Leong <gary@config0.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from config0_publisher.terraform import TFConstructor


def run(workflowargs):

    # instantiate authoring workflow
    workflow = newWorkflow(workflowargs)

    # Add default variables
    workflow.parse.add_required(key="vpc_name",
                                tags="tfvar,db",
                                types="str")

    workflow.parse.add_optional(key="tier_level",
                                types="str,int")

    # vpc_id is only used for "selectors"
    # e.g. you need to create the vpc before getting the id unless
    # using a selector to query the value after creation
    workflow.parse.add_optional(key="vpc_id",
                                types="str",
                                default="null")

    # if eks_cluster is specified, then add the correct tags to the vpc
    workflow.parse.add_optional(key="eks_cluster",
                                types="str")

    # docker image to execute terraform with
    workflow.parse.add_optional(key="aws_default_region",
                                default="eu-west-1",
                                tags="tfvar,db,resource,tf_exec_env",
                                types="str")

    # Add execgroup
    workflow.add_execgroup("config0-hub:::aws_networking::vpc_simple",
                           "tf_execgroup")

    # Add subworkflow
    workflow.add_subworkflow('config0-hub:::config0_core::tf_executor')
    workflow.add_subworkflow('config0-hub:::aws_networking::aws_sg')

    # Initialize
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    # set variables
    _default_tags = {"vpc_name": workflow.vpc_name}

    vpc_tags = _default_tags.copy()
    public_subnet_tags = _default_tags.copy()
    private_subnet_tags = _default_tags.copy()

    # if eks_cluster is provided, we modify the configs
    # if we are using a vpc without a nat, the eks must be in public network
    # the internal lb must also be in public
    if workflow.get_attr("eks_cluster"):
        vpc_tags[f"kubernetes.io/cluster/{workflow.eks_cluster}"] = "shared"
        public_subnet_tags["kubernetes.io/role/elb"] = "1"
        private_subnet_tags["kubernetes.io/role/internal_elb"] = "1"

    workflow.set_variable("vpc_tags",
                          vpc_tags,
                          tags="tfvar",
                          types="dict")

    workflow.set_variable("public_subnet_tags",
                          public_subnet_tags,
                          tags="tfvar",
                          types="dict")

    workflow.set_variable("private_subnet_tags",
                          private_subnet_tags,
                          tags="tfvar",
                          types="dict")

    workflow.set_variable("timeout", 600)

    # use the terraform constructor (helper)
    tf = TFConstructor(workflow=workflow,
                       execgroup_name=workflow.tf_execgroup.name,
                       provider="aws",
                       tf_runtime="tofu:1.11.14",
                       resource_name=workflow.vpc_name,
                       resource_type="vpc")

    tf.include(values={
        "aws_default_region": workflow.aws_default_region,
        "name": workflow.vpc_name,
        "vpc": workflow.vpc_name,
        "vpc_name": workflow.vpc_name
    })

    # Stamp region label so selector match.keys.region resolves this resource.
    # The canonical key is "region" (the short form used by selectors); the workflow
    # input arrives as "aws_default_region" — normalize here, authoring-side, so
    # config0_publisher stays provider-agnostic.
    tf.include(values={
        "labels": {
            "region": workflow.aws_default_region,
            "provider": "aws",
        }
    })

    # publish the info
    tf.output(keys=["aws_default_region",
                    "vpc_name",
                    "vpc_id"])

    # finalize the tf_executor
    workflow.tf_executor.insert(display=True,
                                **tf.get())

    ##################################
    # add security groups
    ##################################
    arguments = {"vpc_name": workflow.vpc_name,
                 "aws_default_region": workflow.aws_default_region}

    if workflow.get_attr("vpc_id"):
        arguments["vpc_id"] = workflow.vpc_id

    if workflow.get_attr("cloud_tags_hash"):
        arguments["cloud_tags_hash"] = workflow.cloud_tags_hash

    if workflow.get_attr("tier_level"):
        arguments["tier_level"] = workflow.tier_level

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'Creating security groups for VPC {workflow.vpc_name}'
    }

    workflow.aws_sg.insert(display=True, **inputargs)

    return workflow.get_results()
