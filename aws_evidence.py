"""Read-only AWS collector. No mutation APIs. Exports only aggregate observations, not customer identifiers."""
import argparse
import json
from datetime import datetime, timezone

CHECKS = {
    'STS': ('Caller identity verification', 'Confirms credentials identify an AWS principal; does not prove IAM authorization or MFA'),
    'C02': ('Account-level S3 public access block', 'All four account-level flags true; bucket/access-point policies not inspected'),
    'C03': ('RDS instance storage encryption', 'All enumerated RDS DB instances encrypted in one selected region; clusters/backups not separately checked'),
    'C05': ('CloudTrail logging', 'At least one visible multi-region trail actively logging; selectors, log integrity and delivery not checked'),
}

def collect(session, region, *, source="AWS SDK read-only API"):
    from botocore.config import Config
    from botocore.exceptions import ClientError, BotoCoreError
    config = Config(connect_timeout=5, read_timeout=10, retries={'max_attempts':2,'mode':'standard'})
    def client(name, r=region): return session.client(name, region_name=r, config=config)
    def observe(cid, fn):
        try:
            status, detail = fn()
        except ClientError as e:
            code = e.response.get('Error',{}).get('Code','ClientError')
            status, detail = 'unknown', 'AWS API returned '+str(code)[:80]
        except BotoCoreError as e:
            status, detail = 'unknown', type(e).__name__
        return {'control':cid,'check':CHECKS[cid][0], 'scope':CHECKS[cid][1],'status':status,'observation':detail}
    account = None
    def identity():
        nonlocal account
        response=client('sts').get_caller_identity()
        account=response.get('Account')
        if not isinstance(account,str) or len(account)!=12 or not account.isdigit():
            account=None
            return 'unknown','Invalid or missing account identity'
        return 'pass','Caller identity resolved; account identifier redacted'
    def s3():
        try:
            flags=client('s3control').get_public_access_block(AccountId=account)['PublicAccessBlockConfiguration']
        except ClientError as e:
            if e.response.get('Error',{}).get('Code') == 'NoSuchPublicAccessBlockConfiguration':
                return 'fail','No account-level block configuration found'
            raise
        keys=('BlockPublicAcls','IgnorePublicAcls','BlockPublicPolicy','RestrictPublicBuckets')
        if not all(type(flags.get(k)) is bool for k in keys):return 'unknown','Incomplete configuration'
        count=sum(flags[k] for k in keys)
        return ('pass' if count==4 else 'fail',f'{count}/4 flags enabled')
    def rds():
        total=encrypted=0
        for page in client('rds').get_paginator('describe_db_instances').paginate():
            for item in page['DBInstances']:
                if type(item.get('StorageEncrypted')) is not bool:return 'unknown','Incomplete encryption metadata'
                total+=1;encrypted+=int(item['StorageEncrypted'])
        if not total:return 'unknown','No DB instances observed; confirm scope'
        return ('pass' if total==encrypted else 'fail',f'{encrypted}/{total} enumerated DB instances encrypted')
    def trail():
        trails=client('cloudtrail').describe_trails(includeShadowTrails=True)['trailList']
        eligible=[t for t in trails if t.get('IsMultiRegionTrail') is True]
        if not eligible:return 'fail','No visible multi-region trail'
        active=0
        for t in eligible:
            status=client('cloudtrail',t['HomeRegion']).get_trail_status(Name=t['TrailARN'])
            if type(status.get('IsLogging')) is not bool:return 'unknown','Incomplete trail status'
            active+=int(status['IsLogging'])
        return ('pass' if active else 'fail',f'{active}/{len(eligible)} visible multi-region trails actively logging')
    resolved=observe('STS',identity)
    checks=[resolved]
    if resolved['status']=='pass':
        checks.extend([observe('C02',s3),observe('C03',rds),observe('C05',trail)])
    else:
        checks.extend({'control':cid,'check':CHECKS[cid][0],'scope':CHECKS[cid][1],
                       'status':'unknown','observation':'Not attempted: caller identity could not be verified'}
                      for cid in ('C02','C03','C05'))
    return {'schema_version':2,'source':source,'region':region,
            'collected_at':datetime.now(timezone.utc).isoformat(),'checks':checks}

def main():
    import boto3
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--region',required=True)
    p.add_argument('--profile',help='Existing authorized AWS CLI profile (prefer temporary SSO credentials)')
    args=p.parse_args()
    print(json.dumps(collect(boto3.Session(profile_name=args.profile),args.region),indent=2))

if __name__=='__main__':main()
