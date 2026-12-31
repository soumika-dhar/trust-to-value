"""Offline AWS SDK lab. Actual boto3 operations intercepted by botocore Stubber; no live network or credentials."""
from contextlib import ExitStack
from boto3 import Session
from botocore.stub import Stubber
from aws_evidence import collect

SCENARIOS = {
    'Healthy baseline':'All selected checks pass in the fixture.',
    'Configuration drift':'S3 blocks incomplete, one RDS database unencrypted, CloudTrail stopped.',
    'Permission denied':'STS identity works, but S3 access is denied; other checks continue.',
    'Expired credentials':'STS fails; downstream calls are blocked, not counted as passes.',
    'Empty RDS inventory':'No database instances discovered; scope must be confirmed.',
}
SERVICES = {'STS':'AWS STS','C02':'Amazon S3','C03':'Amazon RDS','C05':'AWS CloudTrail'}
OPERATIONS = {'STS':['sts:GetCallerIdentity'],'C02':['s3:GetAccountPublicAccessBlock'],
              'C03':['rds:DescribeDBInstances'],'C05':['cloudtrail:DescribeTrails','cloudtrail:GetTrailStatus']}
NEXT_ACTION = {
    'STS':'Ask the technical owner to validate the authorized role and temporary credential session. Never request passwords or secret keys.',
    'C02':'Confirm account and bucket scope with the cloud owner; review all four public access block flags and exceptions.',
    'C03':'Ask the database owner for an encryption remediation plan, migration impact and validation evidence.',
    'C05':'Ask the logging owner to confirm trail configuration, event selectors, log delivery, retention and integrity.',
}
ACCOUNT='000000000000'
TRAIL='arn:aws:cloudtrail:REGION:000000000000:trail/demo-trail'

def run_demo(scenario,region):
    if scenario not in SCENARIOS:raise ValueError('Unknown scenario')
    if region not in ('ap-south-1','us-east-1','us-west-2','eu-west-1'):raise ValueError('Unsupported demo region')
    fixtures={cid:[] for cid in SERVICES}
    with ExitStack() as stack:
        session=Session(aws_access_key_id='DEMO_NOT_REAL',aws_secret_access_key='DEMO_NOT_REAL',region_name=region)
        clients={};stubs={}
        class Offline:
            def client(self,service,region_name,config):
                # Never create an unstubbed SDK client.
                return clients[service]
        for service in ('sts','s3control','rds','cloudtrail'):
            clients[service]=session.client(service,region_name=region)
            stubs[service]=stack.enter_context(Stubber(clients[service]))
        def response(cid,service,operation,payload,params):
            stubs[service].add_response(operation,payload,params)
            fixtures[cid].append({'api':operation,'synthetic_response':payload})
        def error(cid,service,operation,code,params):
            stubs[service].add_client_error(operation,service_error_code=code,service_message='Synthetic lab exception',expected_params=params)
            fixtures[cid].append({'api':operation,'synthetic_error':code})
        if scenario=='Expired credentials':
            error('STS','sts','get_caller_identity','ExpiredToken',{})
        else:
            response('STS','sts','get_caller_identity',{'Account':ACCOUNT,'Arn':f'arn:aws:iam::{ACCOUNT}:role/demo-reader','UserId':'DEMO_READER'}, {})
            if scenario=='Permission denied':
                error('C02','s3control','get_public_access_block','AccessDenied',{'AccountId':ACCOUNT})
            else:
                flags=dict.fromkeys(('BlockPublicAcls','IgnorePublicAcls','BlockPublicPolicy','RestrictPublicBuckets'),True)
                if scenario=='Configuration drift':flags['BlockPublicPolicy']=False
                response('C02','s3control','get_public_access_block',{'PublicAccessBlockConfiguration':flags},{'AccountId':ACCOUNT})
            if scenario=='Empty RDS inventory':
                response('C03','rds','describe_db_instances',{'DBInstances':[]},{})
            else:
                # Exercise the real SDK paginator across two fixture pages.
                response('C03','rds','describe_db_instances',{'DBInstances':[{'DBInstanceIdentifier':'demo-db-01','StorageEncrypted':True}],'Marker':'demo-page-2'}, {})
                response('C03','rds','describe_db_instances',{'DBInstances':[{'DBInstanceIdentifier':'demo-db-02','StorageEncrypted':scenario!='Configuration drift'}]},{'Marker':'demo-page-2'})
            arn=TRAIL.replace('REGION',region)
            response('C05','cloudtrail','describe_trails',{'trailList':[{'TrailARN':arn,'HomeRegion':region,'IsMultiRegionTrail':True}]},{'includeShadowTrails':True})
            response('C05','cloudtrail','get_trail_status',{'IsLogging':scenario!='Configuration drift'},{'Name':arn})
        report=collect(Offline(),region,source='SYNTHETIC AWS SDK fixture (offline; no live API calls)')
        for stub in stubs.values():stub.assert_no_pending_responses()
    report.update({'scenario':scenario,'synthetic_api_responses':fixtures})
    return report
