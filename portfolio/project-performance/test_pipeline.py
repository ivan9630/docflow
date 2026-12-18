import io, sqlite3, unittest
import pipeline

class Check(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(self.db.execute('SELECT count(*) FROM fact').fetchone()[0],72)
        self.assertEqual(self.db.execute('SELECT count(*) FROM rejects').fetchone()[0],5)
    def test_audit(self):
        self.assertEqual(dict(self.db.execute('SELECT reason,count(*) FROM rejects GROUP BY reason')),{'duplicate grain':1,'inconsistent sector':1,'invalid value':3})
    def test_totals(self):
        self.assertEqual(self.db.execute('SELECT sum(actual-plan) FROM fact').fetchone()[0],32400)
        self.assertEqual(self.db.execute('SELECT sum(variance) FROM kpi').fetchone()[0],32400)
    def test_fk(self):
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_grain(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('INSERT INTO fact SELECT * FROM fact LIMIT 1')
    def test_workbook(self):
        from openpyxl import load_workbook
        b=io.BytesIO()
        pipeline.workbook(self.db).save(b)
        w=load_workbook(b)
        self.assertEqual(w.sheetnames,['Portfolio','KPI','Facts','Rejects'])
        self.assertTrue(w['Portfolio']['B2'].value.startswith('=SUMIF'))
        self.assertEqual(w['Facts'].max_row,73)
    def setUp(self): self.db=pipeline.build(pipeline.fixture())
