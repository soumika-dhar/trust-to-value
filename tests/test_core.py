import unittest
from core import *
class TestCore(unittest.TestCase):
    def setUp(self): self.db=connect()
    def tearDown(self): self.db.close()
    def test_cohort(self):
        self.assertEqual(sum(a['arr_cents'] for a in accounts(self.db)),42000000)
        self.assertEqual(cohort(self.db)['grr'],99.5)
        self.assertEqual(cohort(self.db)['nrr'],105)
    def test_evaluation(self):
        self.assertEqual(evaluate('iam_mfa',{'iam_mfa':True},NOW,7)[0],'pass')
        self.assertEqual(evaluate('iam_mfa',{'iam_mfa':False},NOW,7)[0],'fail')
        self.assertEqual(evaluate('iam_mfa',{'iam_mfa':1},NOW,7)[0],'unknown')
        self.assertEqual(evaluate('iam_mfa',{},NOW,7)[0],'unknown')
        self.assertEqual(evaluate('iam_mfa',{'iam_mfa':True},'2027-01-01T09:00:00Z',7)[0],'stale')
        self.assertEqual(evaluate('iam_mfa',{'iam_mfa':True},'2027-01-13T09:00:00Z',7)[0],'unknown')
        self.assertEqual(evaluate('iam_mfa',{'iam_mfa':True},NOW,7,connector='error')[0],'unknown')
        self.assertEqual(evaluate('iam_mfa',None,None,7,applicable=False)[0],'not_applicable')
        self.assertEqual(evaluate('db_ingress',{'public_db_ingress':False},NOW,7)[0],'pass')
        self.assertEqual(evaluate('s3_block',{'block_public_acls':True,'ignore_public_acls':True,'block_public_policy':True,'restrict_public_buckets':False},NOW,7)[0],'fail')
    def test_recovery(self):
        self.assertEqual(readiness(self.db,'CLM'),12.5)
        original=controls(self.db,'NEX')
        scan(self.db,'CLM'); scan(self.db,'CLM')
        self.assertEqual(sum(c['active_task'] for c in controls(self.db,'CLM')),7)
        recover_aws(self.db,'CLM')
        self.assertEqual(readiness(self.db,'CLM'),75)
        self.assertEqual(controls(self.db,'NEX'),original)
        self.assertEqual(sum(c['active_task'] for c in controls(self.db,'CLM')),7)
        with self.assertRaises(ValueError):confirm_task(self.db,'CLM','C06')
        for c in controls(self.db,'CLM'):
            if c['status']=='pass' and c['active_task']:confirm_task(self.db,'CLM',c['id'])
        self.assertEqual(sum(c['active_task'] for c in controls(self.db,'CLM')),2)
        self.assertEqual(one(self.db,"select probability from renewal where account_id='CLM' and outcome='forecast'")['probability'],.55)
        self.assertEqual(self.db.execute('pragma foreign_key_check').fetchall(),[])
    def test_roi(self):
        self.assertAlmostEqual(roi(160,110,65,84000,8000)['roi'],-57.60869565)
        self.assertAlmostEqual(roi(160,30,65,84000,8000)['roi'],10.2173913)
        self.assertIsNone(roi(20,30,65,0,0)['roi'])
    def test_session_isolation(self):
        other=connect()
        recover_aws(self.db,'CLM')
        self.assertEqual(readiness(other,'CLM'),12.5)
        other.close()
if __name__=='__main__':unittest.main()
