import unittest
from core import connect, recover_aws, confirm_task, one
from operations import initialize_ops, advance_case, risk_review, qualify

class OperationsTest(unittest.TestCase):
    def setUp(self):
        self.db=connect();initialize_ops(self.db)
    def tearDown(self):self.db.close()
    def test_support(self):
        with self.assertRaises(ValueError):advance_case(self.db,'CLM','SUP01','verified','Skip')
        advance_case(self.db,'CLM','SUP01','acknowledged','CSM confirms audit impact')
        advance_case(self.db,'CLM','SUP01','diagnosed','Read-only role denied')
        with self.assertRaises(ValueError):advance_case(self.db,'CLM','SUP01','verified','Unverified')
        recover_aws(self.db,'CLM')
        advance_case(self.db,'CLM','SUP01','verified','Five AWS checks passing')
        advance_case(self.db,'CLM','SUP01','resolved','Customer confirms evidence access')
        self.assertEqual(one(self.db,'select state from support_case')['state'],'resolved')
        self.assertEqual(len(self.db.execute("select * from activity_log where object_id='SUP01'").fetchall()),4)
    def test_risk(self):
        with self.assertRaises(ValueError):risk_review(self.db,'CLM','RISK01',1,3,'mitigate','Test','closed')
        recover_aws(self.db,'CLM')
        with self.assertRaises(ValueError):risk_review(self.db,'CLM','RISK01',1,3,'mitigate','Test','closed')
        confirm_task(self.db,'CLM','C02')
        risk_review(self.db,'CLM','RISK01',1,3,'mitigate','Owner verified evidence and closure','closed')
        self.assertEqual(one(self.db,'select status from risk')['status'],'closed')
    def test_qualification(self):
        with self.assertRaises(ValueError):qualify(self.db,'NEX','OP02','proposed',.5,'Need','Sponsor','Budget','Next')
        with self.assertRaises(ValueError):qualify(self.db,'NEX','OP02','qualified',.5,'Need','','Budget','Next')
        qualify(self.db,'NEX','OP02','qualified',.5,'Second scope','CFO','Q2','Discovery')
        qualify(self.db,'NEX','OP02','proposed',.7,'Second scope','CFO','Q2','Proposal')
        self.assertEqual(one(self.db,"select stage from opportunity where account_id='NEX'")['stage'],'proposed')
        with self.assertRaises(ValueError):qualify(self.db,'NEX','OP02','won',1,'Need','Sponsor','Budget','Next')
        self.assertEqual(self.db.execute('pragma foreign_key_check').fetchall(),[])
if __name__=='__main__':unittest.main()
