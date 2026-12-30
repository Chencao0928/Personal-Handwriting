"""Network-free regression tests. Run from the package root using unittest discovery."""
import base64
from io import BytesIO
import json
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from pypdf import PdfReader
from docx import Document
import numpy as np

root = Path(__file__).resolve().parents[1]
scripts=root/'scripts'
sys.path.insert(0,str(scripts))
import notes
import style
import proof
import providers

sample=root/'examples/sample.png'
plate=root/'examples/ink.png'
content=root/'examples/content.txt'
template=root/'examples/airmail.pdf'


class Tests(unittest.TestCase):
    def setUp(self):
        ctx=tempfile.TemporaryDirectory()
        self.addCleanup(ctx.cleanup)
        self.tmp=Path(ctx.name)

    def cli(self,*args,fail=False):
        result=subprocess.run([sys.executable,str(scripts/'notes.py'),*map(str,args)],
                              cwd=self.tmp,capture_output=True,text=True,encoding='utf-8',errors='replace')
        self.assertEqual(result.returncode==0,not fail,result.stdout+result.stderr)
        return result.stdout+result.stderr

    def test_split(self):
        self.assertEqual(notes.plan('3,3,3,3,2',14),[3,3,3,3,2])
        self.assertEqual(notes.plan(None,5),[1,3,1])
        with self.assertRaises(ValueError): notes.plan('1,2',4)
        text='第一段。abc\n\n第2段？！\f第三页。'
        self.assertEqual(proof.clean(''.join(notes.split(text,3,4))),proof.clean(text))
        self.assertEqual(notes.split('上午\f下午',20,3),['上午','下午'])

    def test_profile(self):
        for mode in style.MODES:
            p=style.check(style.profile([sample],mode))
            self.assertNotIn(str(sample),json.dumps(p))
            self.assertGreater(p['samples'][0]['estimated_rows'],2)
        p['size']=-.1
        with self.assertRaises(ValueError): style.check(p)

    def test_cursiveness(self):
        auto=style.profile([sample])
        self.assertIsNone(auto["cursiveness"])
        old=dict(auto)
        old.pop("cursiveness")
        self.assertEqual(style.writing_direction(auto),style.writing_direction(old))
        default=style.profile([sample],"cursive")
        self.assertEqual(default["cursiveness"],85)
        for val in (0,35,55,75,85,100):
            item=style.profile([sample],"cursive",cursiveness=val)
            self.assertIn(f"{val}/100",providers.prompt("测试",item))
        for bad in (-1,101,16.3,True):
            with self.assertRaises(ValueError):style.profile([sample],"cursive",cursiveness=bad)
        self.cli("init","cursive","--text",content,"--samples",sample,"--mode","cursive","--cursiveness",100)
        self.cli("request","cursive","--page",1)
        self.assertIn("100/100",notes.read(self.tmp/'cursive/requests/001.json')['prompt'])
        self.cli("render","cursive","--page",1,"--plate",plate)
        self.assertTrue((self.tmp/'cursive/p001-v001/preview.png').exists())

    def test_diff(self):
        actual='雨后\n钟声响了3次'
        changes=proof.diff('雨后\n\n钟声响了2次。',actual)['changes']
        self.assertEqual(changes[0]['line'],2)
        self.assertTrue(changes[0]['number'])
        self.assertEqual(changes[1]['expected'],'。')
        self.assertEqual(proof.diff('一 二','一\n二')['status'],'text-match')
        self.assertEqual(proof.diff('一','一',[dict(confidence=.3)])['status'],'review')

    def test_api_contracts(self):
        encoded=base64.b64encode(plate.read_bytes()).decode()
        for name in ['openai','gemini']:
            request=providers.payload(name,'test-model','试写',[sample],'mock')
            self.assertNotIn(str(sample).encode(),request.data)
            if name=='openai':
                self.assertIn(b'name="image[]"',request.data)
                response={'data':[{'b64_json':encoded}]}
            else:
                parts=json.loads(request.data)['contents'][0]['parts']
                self.assertEqual(base64.b64decode(parts[1]['inlineData']['data']),sample.read_bytes())
                response={'candidates':[{'content':{'parts':[{'inlineData':{'data':encoded}}]}}]}
            self.assertEqual(providers.extract(name,response),plate.read_bytes())
            with patch('providers.build_opener') as op:
                with self.assertRaises(ValueError): providers.remote(name,'t','',[sample],False)
                op.assert_not_called()

    def test_template_and_patch(self):
        self.cli('init','j','--text',content,'--samples',sample,'--template',template,
                 '--width','163','--top','48','--gap','14.2')
        self.cli('render','j','--page',1,'--plate',plate,'--threshold',56)
        self.cli('request','j','--page',1,'--line',12)
        prompt=notes.read(self.tmp/'j/requests/001-line12.json')['prompt']
        self.assertTrue(prompt.endswith('天色还早，风也没有停。'))
        self.cli('render','j','--page',1,'--line',12,'--plate',root/'examples/line12.png')
        a,b=[np.asarray(Image.open(self.tmp/f'j/p001-v00{i}/preview.png')) for i in (1,2)]
        self.assertTrue((a[:1150]==b[:1150]).all())
        self.assertTrue((a[1150:]!=b[1150:]).any())
        self.assertTrue((a[:,:,0]!=a[:,:,1]).any())
        self.cli('review','j','--page',1,fail=True)
        self.cli('review','j','--page',1,'--accept-diff')
        self.cli('approve','j','--batch',1)
        self.cli('export','j','--word','test.docx','--dpi',300,'--pdf','test.pdf')
        self.assertEqual(len(PdfReader(self.tmp/'test.pdf').pages),1)
        self.assertEqual(len(Document(self.tmp/'test.docx').inline_shapes),1)
        self.cli('reopen','j','--page',1)
        self.cli('export','j','--pdf','locked.pdf',fail=True)

    def test_batch_resume(self):
        import shutil
        (self.tmp/'src.txt').write_text((content.read_text(encoding='utf-8')+'\f')*3,encoding='utf-8')
        self.cli('init','j','--text','src.txt','--samples',sample,'--paper','grid',
                 '--gap',14,'--plan','1,2')
        self.cli('request','j','--page',2,fail=True)
        self.cli('approve','j','--batch',1,fail=True)
        for n in (1,2,3):
            shutil.copyfile(plate,self.tmp/f'j/incoming/{n:03}.png')
            self.cli('resume','j')
            j=notes.read(self.tmp/'j/job.json')
            self.assertEqual(sum(p['revision'] is not None for p in j['pages']),n)
            if n==1:
                self.cli('review','j','--page',1,'--accept-diff')
                self.cli('approve','j','--batch',1)
        self.cli('resume','j')
        self.assertTrue(all(p['counter']==1 for p in notes.read(self.tmp/'j/job.json')['pages']))
        (self.tmp/'j/p002-v001/page.pdf').write_bytes(b'wrong revision')
        self.assertIn("Changed page artifact",self.cli('review','j','--page',2,'--accept-diff',fail=True))

    @unittest.skipUnless(importlib.util.find_spec('rapidocr_onnxruntime'),'optional OCR not installed')
    def test_ocr(self):
        read,boxes=proof.recognize(plate)
        self.assertTrue(boxes)
        self.assertIn('河边',read)
        self.assertIn('纸飞机',read)


if __name__=='__main__':
    unittest.main()
