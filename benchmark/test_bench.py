import unittest, tempfile, contextlib, io
from bench import *

class Audit(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.d=Path(self.t.name)/'pilot'
        self.out=contextlib.redirect_stdout(io.StringIO())
        self.out.__enter__()
        self.addCleanup(self.out.__exit__,None,None,None)
        init(self.d,1,['F01'])
        with (self.d/'review.csv').open() as f:
            self.r=list(csv.DictReader(f))
        self.key=json.loads((self.d/'private/key.json').read_text())
        self.b,self.a=sorted(self.r,key=lambda r:self.key[r['clip']][2])
        p=self.d/'settings.json'
        p.write_text(json.dumps({k:v or 'fixture' for k,v in json.loads(p.read_text()).items()}))

    def run_report(self):
        write_rows(self.d/'review.csv',self.r)
        return '\n'.join(report(self.d))

    def rate(self,r):
        r.update(dict.fromkeys(SCORES,'1'),status='rated')
        (self.d/'media'/(r['clip']+'.mp4')).write_bytes(r['clip'].encode())

    def test_pending(self):
        self.rate(self.a)
        self.assertIn('0 / 1 | —',self.run_report())

    def test_defect(self):
        self.rate(self.a)
        self.rate(self.b)
        self.b.update(first='0')
        with self.assertRaises(ValueError): self.run_report()
        self.b.update(first_bad_seconds='3.2',bad_frames='1',notes='glasses warp')
        self.assertIn('1 / 1 | 0 | 1 | 1 / 0 / 0',self.run_report())

    def test_failure(self):
        self.rate(self.b)
        self.a.update(status='failed',notes='no output')
        self.assertIn('0 / 0 / 1',self.run_report())

    def test_duplicate(self):
        for r in self.r:
            self.rate(r)
            (self.d/'media'/(r['clip']+'.mp4')).write_bytes(b'same')
        with self.assertRaisesRegex(ValueError,'duplicate video'): self.run_report()

    def test_incomplete(self):
        self.rate(self.a)
        self.a.update(second='')
        with self.assertRaisesRegex(ValueError,'0/1'): self.run_report()

    def test_missing_row(self):
        self.r.pop()
        with self.assertRaisesRegex(ValueError,'missing'): self.run_report()

    def test_plan(self):
        d=self.d.parent/'full'
        init(d,live=True)
        self.assertEqual(len(list((d/'private').glob('*.txt'))),48)
        self.assertIn('48 pending','\n'.join(report(d)))
        with self.assertRaises(FileExistsError): init(d)

if __name__=='__main__': unittest.main()
