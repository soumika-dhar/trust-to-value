import unittest
from core import connect, recover_aws, scan, one
from lifecycle import initialize, milestones, record_milestone, time_to_value, qbr_html

class LifecycleTest(unittest.TestCase):
    def setUp(self):
        self.db=connect()
        initialize(self.db)
    def tearDown(self):self.db.close()
    def test_init_and_gates(self):
        initialize(self.db)
        self.assertEqual(len(milestones(self.db,'CLM')),7)
        self.assertEqual(time_to_value(self.db,'CLM'),30)
        with self.assertRaises(ValueError):record_milestone(self.db,'CLM','M05','complete','Approved')
        with self.assertRaises(ValueError):record_milestone(self.db,'CLM','M04','complete','  ')
        record_milestone(self.db,'CLM','M04','complete','Sponsor signed plan')
        record_milestone(self.db,'CLM','M05','blocked','AWS access error')
        with self.assertRaises(ValueError):record_milestone(self.db,'CLM','M05','complete','Approved')
        recover_aws(self.db,'CLM')
        with self.assertRaises(ValueError):record_milestone(self.db,'CLM','M05','complete','Approved')
        scan(self.db,'CLM',['C06','C08'],fresh=True)
        record_milestone(self.db,'CLM','M05','complete','Evidence reviewed')
        with self.assertRaises(ValueError):record_milestone(self.db,'CLM','M06','complete','Approved')
        self.db.execute("update success_goal set actual=target,status='achieved' where account_id='CLM' and id='G01'")
        record_milestone(self.db,'CLM','M06','complete','GRC lead validated target')
        self.assertEqual(one(self.db,"select status from milestone where account_id='NEX' and id='M05'")['status'],'planned')
        self.assertEqual(self.db.execute('pragma foreign_key_check').fetchall(),[])
    def test_export(self):
        record_milestone(self.db,'CLM','M04','blocked','<script>alert(1)</script>')
        out=qbr_html(self.db,'CLM',(160,110,65,84000,8000))
        self.assertIn('CloudMesh',out)
        self.assertIn('-57.6%',out)
        self.assertIn('&lt;script&gt;',out)
        self.assertNotIn('<script>',out)
        self.assertIn('55%',out)
if __name__=='__main__':unittest.main()
