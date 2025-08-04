//lib/constructs/create-agentcore-execution-role-construct.ts
import * as cdk from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as iam from 'aws-cdk-lib/aws-iam';

export interface CreateAgentcoreExecutionRoleConstructProps extends cdk.StackProps {
    region: string;
    account: string;
    agentName: string;
}

export class CreateAgentcoreExecutionRoleConstruct extends Construct {
    public readonly runtimeRole: iam.Role;

    constructor(scope: Construct, id: string, props: CreateAgentcoreExecutionRoleConstructProps) {
        super(scope, id);

        this.runtimeRole = new iam.Role(this, 'AgentCoreRuntimeRole', {
          assumedBy: new iam.ServicePrincipal('bedrock-agentcore.amazonaws.com', {
            conditions: {
              StringEquals: { 'aws:SourceAccount': props.account },
              ArnLike: {
                'aws:SourceArn': `arn:aws:bedrock-agentcore:${props.region}:${props.account}:*`
              }
            }
          }),
          description: `Execution role for AgentCore Runtime agent ${props.agentName}`,
          roleName: `AgentCoreRuntime-${props.agentName}-${props.region}`
        });

       // Attach managed inline policy per documentation
        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          sid: 'ECRImageAccess',
          effect: iam.Effect.ALLOW,
          actions: [
            'ecr:BatchGetImage',
            'ecr:GetDownloadUrlForLayer'
          ],
          resources: [`arn:aws:ecr:${props.region}:${props.account}:repository/*`]
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          effect: iam.Effect.ALLOW,
          actions: [
            'logs:DescribeLogStreams',
            'logs:CreateLogGroup'
          ],
          resources: [`arn:aws:logs:${props.region}:${props.account}:log-group:/aws/bedrock-agentcore/runtimes/*`]
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          effect: iam.Effect.ALLOW,
          actions: [
            'logs:DescribeLogGroups'
          ],
          resources: [`arn:aws:logs:${props.region}:${props.account}:log-group:*`]
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          effect: iam.Effect.ALLOW,
          actions: [
            'logs:CreateLogStream',
            'logs:PutLogEvents'
          ],
          resources: [`arn:aws:logs:${props.region}:${props.account}:log-group:/aws/bedrock-agentcore/runtimes/*:log-stream:*`]
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          sid: 'ECRTokenAccess',
          effect: iam.Effect.ALLOW,
          actions: ['ecr:GetAuthorizationToken'],
          resources: ['*']
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          effect: iam.Effect.ALLOW,
          actions: [
            'xray:PutTraceSegments',
            'xray:PutTelemetryRecords',
            'xray:GetSamplingRules',
            'xray:GetSamplingTargets'
          ],
          resources: ['*']
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          effect: iam.Effect.ALLOW,
          actions: ['cloudwatch:PutMetricData'],
          resources: ['*'],
          conditions: {
            StringEquals: {
              'cloudwatch:namespace': 'bedrock-agentcore'
            }
          }
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          sid: 'GetAgentAccessToken',
          effect: iam.Effect.ALLOW,
          actions: [
            'bedrock-agentcore:GetWorkloadAccessToken',
            'bedrock-agentcore:GetWorkloadAccessTokenForJWT',
            'bedrock-agentcore:GetWorkloadAccessTokenForUserId'
          ],
          resources: [
            `arn:aws:bedrock-agentcore:${props.region}:${props.account}:workload-identity-directory/default`,
            `arn:aws:bedrock-agentcore:${props.region}:${props.account}:workload-identity-directory/default/workload-identity/${props.agentName}-*`
          ]
        }));

        this.runtimeRole.addToPolicy(new iam.PolicyStatement({
          sid: 'BedrockModelInvocation',
          effect: iam.Effect.ALLOW,
          actions: [
            'bedrock:InvokeModel',
            'bedrock:InvokeModelWithResponseStream'
          ],
          resources: [
            'arn:aws:bedrock:*::foundation-model/*',
            `arn:aws:bedrock:${props.region}:${props.account}:*`
          ]
        }));

    }
}