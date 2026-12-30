"""Local English regression and end-to-end demo checks."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import numpy as np
from pypdf import PdfReader
from PIL import Image

root=Path(__file__).resolve().parents[1]
scripts=root/'scripts'
sys.path.insert(0,str(scripts))
import english
import notes
import proof
import providers
import rhythm
import style

sample=root/'examples/english-sample.png'


class EnglishTest(unittest.TestCase):
    def test_words(self):
        self.assertEqual(english.language("I'm here."),'en')
        self.assertEqual(english.language('中文 A'),'zh')
        text="I can't re-check.\n\nWait https://example.org/now"
        rows=notes.split(text,4,12,'en')[0]
        self.assertEqual(rows,"I can't\nre-check.\n\nWait\nhttps://example.org/now")
        self.assertEqual(english.paragraphs(rows),[3])

    def test_compare(self):
        self.assertEqual(proof.diff('你 好','你好')['changes'],[])
        self.assertEqual(proof.diff('a\nb','a  b',language='en')['changes'],[])
        changes=proof.diff('At home','athome',language='en')['changes']
        self.assertTrue(any(e['case_only'] for e in changes))
        self.assertTrue(any(e['word_boundary'] for e in changes))

    def test_reference(self):
        profile=style.profile([sample],mode='cursive',language='en')
        e=profile['english']['estimates']
        self.assertTrue(10<e['slant_deg']<30)
        for k in ['gap_spread','pitch_spread','height_spread','baseline_spread']:
            self.assertGreater(e[k],0)
        self.assertIn('85/100',providers.prompt("It's Sunday.",profile))
        self.assertIn('x-height',providers.prompt('A',profile))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'blank.png'
            Image.new('L',(200,300),255).save(path)
            self.assertFalse(english.analyze([path])['estimates'])

    def test_rhythm(self):
        p=dict(strength=1.,baseline=1.,size=1.,spacing=1.,cursiveness=90)
        params=rhythm.parameters(p,False)
        self.assertGreater(params['drift'],rhythm.parameters(p,True)['drift'])
        def pitch(seed):
            return list(rhythm.pitch_steps(np.arange(7),[4],params,seed))
        steps=pitch(11)
        self.assertEqual(steps,pitch(11))
        self.assertNotEqual(steps,pitch(12))
        self.assertGreater(steps[2],1.3)
        self.assertGreater(np.std(steps[3:]),.01)
        group=[(np.array([[x,0.],[x+20.,1.]]),['m','l']) for x in [0.,32.,68.]]
        dx,y,h=rhythm.offsets(group,0.,1.,10.,0.,params,11,0)
        self.assertTrue(np.all(dx[::2]==dx[1::2]))
        self.assertTrue(np.ptp(dx)>0 and np.ptp(y)>0 and np.ptp(h)>0)
        self.assertGreater(rhythm.clearance(({1:13},{1:20}),({1:1},{1:10})),0)

    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'page'
            def run(action,*args):
                proc=subprocess.run([sys.executable,scripts/'notes.py',action,path,*args],
                                    cwd=root,capture_output=True)
                self.assertEqual(proc.returncode,0,proc.stderr)
            run('init','--samples',sample,'--text','examples/english.txt','--template',
                'examples/airmail.pdf','--top','52','--width','170','--gap','16','--mode','cursive')
            self.assertEqual(notes.read(path/'profile.json')['language'],'en')
            run('render','--page','1','--plate','examples/english-ink.png')
            folder=path/'p001-v001'
            c=notes.read(folder/'calibration.json')
            self.assertEqual(c['output']['rows_used'],10)
            self.assertGreater(c['output']['baseline_spread'],c['plate']['baseline_spread'])
            self.assertEqual(len(PdfReader(folder/'page.pdf').pages),1)
