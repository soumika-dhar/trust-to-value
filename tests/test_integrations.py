import unittest
from botocore.exceptions import ClientError
from framework_mapping import mapped_controls, SOC, ISO, GDPR
from core import connect, recover_aws
from aws_evidence import collect

class MockAWS:
    def __init__(self, denied=False, empty=False):
        self.denied=denied;self.empty=empty
    def client(self,*a,**kw):return self
    def get_caller_identity(self):return {'Account':'123456789012'}
    def get_public_access_block(self,**kw):
        if self.denied:raise ClientError({'Error':{'Code':'AccessDenied'}},'GetPublicAccessBlock')
        return {'PublicAccessBlockConfiguration':dict.fromkeys(['BlockPublicAcls','IgnorePublicAcls','BlockPublicPolicy','RestrictPublicBuckets'],True)}
    def get_paginator(self,*a):return self
    def paginate(self):
        yield {'DBInstances':[] if self.empty else [{'StorageEncrypted':True}]}
        if not self.empty:yield {'DBInstances':[{'StorageEncrypted':False}]}
    def describe_trails(self,**kw):
        return {'trailList':[{'IsMultiRegionTrail':True,'HomeRegion':'ap-south-1','TrailARN':'arn:private'}]}
    def get_trail_status(self,**kw):return {'IsLogging':True}

class Integrations(unittest.TestCase):
    def test_crosswalk_tracks_evidence(self):
        db=connect()
        self.assertEqual(len(mapped_controls(db,'CLM',SOC)),8)
        self.assertEqual(len(mapped_controls(db,'CLM',ISO)),8)
        self.assertEqual(len(mapped_controls(db,'CLM',GDPR)),4)
        self.assertEqual(mapped_controls(db,'CLM',SOC)[1]['Selected check'],'stale')
        recover_aws(db,'CLM')
        self.assertEqual(mapped_controls(db,'CLM',SOC)[1]['Selected check'],'pass')
    def test_sdk_observations(self):
        report=collect(MockAWS(),'ap-south-1')
        self.assertEqual([x['status'] for x in report['checks']],['pass','fail','pass'])
        self.assertNotIn('123456789012',str(report))
        self.assertNotIn('arn:private',str(report))
    def test_unknown_not_pass(self):
        report=collect(MockAWS(denied=True,empty=True),'ap-south-1')
        self.assertEqual([x['status'] for x in report['checks']],['unknown','unknown','pass'])
