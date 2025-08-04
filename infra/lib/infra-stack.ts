import * as cdk from 'aws-cdk-lib';
import {Construct} from 'constructs';
import {CreateAgentcoreExecutionRoleConstruct} from './constructs/create-agentcore-execution-role-construct';
import {BuildDockerImageConstruct} from "./constructs/build-docker-image-construct";

export class InfraStack extends cdk.Stack {
    constructor(scope: Construct, id: string, props?: cdk.StackProps) {
        super(scope, id, props);

        const region = "eu-central-1";
        const account = this.account;
        const agentName = 'ReadingListAgent';

        // Create the AgentCore execution role construct
        const agentCoreExecutionRole = new CreateAgentcoreExecutionRoleConstruct(this, 'AgentCoreExecutionRoleConstruct', {
            region: region,
            account: account,
            agentName: agentName,
        });

        const ecrRepositoryConstruct = new BuildDockerImageConstruct(this, 'EcrRepoWithImage', {
            dockerAssetPath: '../app', // path to your Dockerfile
        });

        // log the role ARN
        new cdk.CfnOutput(this, 'AgentCoreExecutionRoleArn', {
            value: agentCoreExecutionRole.runtimeRole.roleArn,
            description: 'The ARN of the AgentCore execution role',
            exportName: 'AgentCoreExecutionRoleArn'
        });

        // log the image URI if available
        if (ecrRepositoryConstruct.imageUri) {
            new cdk.CfnOutput(this, 'EcrImageUri', {
                value: ecrRepositoryConstruct.imageUri,
                description: 'The URI of the Docker image in ECR',
                exportName: 'EcrImageUri'
            });
        }

    }
}
