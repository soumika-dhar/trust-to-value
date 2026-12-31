# Read-only AWS evidence integration

The public demo uses synthetic data and does not hold AWS credentials. The optional local collector makes real read-only AWS SDK calls using an **already authorized** AWS profile. Do not enter credentials in the public app or commit them. No resources are provisioned or changed. Use temporary SSO credentials, a dedicated least-privilege role, and an authorized sandbox; normal provider charges for existing resources or service usage may apply.

## Run locally
```bash
pip install -r requirements-aws.txt
aws sso login --profile YOUR_AUTHORIZED_PROFILE
python aws_evidence.py --profile YOUR_AUTHORIZED_PROFILE --region ap-south-1
```
For local Streamlit integration only, install the application requirements as well, set AWS_PROFILE to that authorized profile, set TTV_ENABLE_LOCAL_AWS=1, and run streamlit run app.py. Do not enable this flag on a publicly accessible deployment.

## Minimum actions for collector role
- sts:GetCallerIdentity (identity check)
- s3:GetAccountPublicAccessBlock (account-level configuration)
- rds:DescribeDBInstances (paginated regional inventory)
- cloudtrail:DescribeTrails, cloudtrail:GetTrailStatus (trail configuration/status)

Scope permissions to resources where AWS supports resource scoping. GetCallerIdentity does not require explicit permission. Do not use an administrator role. Review AWS IAM service authorization documentation before provisioning policies.

## Evidence and boundaries
Aggregate observations and timestamp only: no IDs, ARNs, names, raw logs or customer records exported. Access denied and API failures remain unknown; no database instances is unknown, not a pass. Each regional test is limited to the observed account and region. A single snapshot does not establish operating effectiveness. Local results are kept separately from synthetic customer metrics, so a real AWS test cannot falsely improve fictional readiness or renewal forecasts.
Live access against an authorized AWS account has not been verified by the portfolio authoring environment. The collector is not a production multitenant SaaS connector; production use would require tenant isolation, cross-account role trust/external ID, background jobs, durable encrypted storage, retries and monitoring, credential rotation, and security review.

## Public interactive SDK lab (v0.5)
Open Technical assurance → AWS SDK integration. Run any of five offline scenarios. The application uses actual boto3 client methods and paginators with botocore Stubber intercepting every response. Dummy credentials are used solely to instantiate offline clients; no AWS account or network is contacted. Each service exposes the exact IAM action, synthetic response, observation and follow-up. STS verifies caller identity first; failure blocks all other checks as unknown. The synthetic report is independent of account metrics and is not real cloud evidence.
