import json
import unittest
from unittest.mock import patch, MagicMock
from local_editor import extract_local, request_body


class LocalTests(unittest.TestCase):
    def setUp(self):
        self.s={'s':'Demo 12.'}; self.t={'k':dict(event='demo',field='quantity',question='How many?',cardinality='single',required=True)}
        self.completion={'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'candidates':[dict(target='k',source='s',excerpt='Demo 12.',value='12')]})}}]}
    def invoke(self,status=200,raw=None):
        with patch('local_editor.http.client.HTTPConnection') as cls:
            conn=cls.return_value; res=conn.getresponse.return_value; res.status=status
            res.read.return_value=raw if raw is not None else json.dumps(self.completion).encode()
            try: return extract_local(self.s,self.t,'local-test',port=12345)
            finally:
                cls.assert_called_once_with('127.0.0.1',12345,timeout=120)
                conn.close.assert_called_once()
                self.assertEqual(conn.request.call_args.args[:2],('POST','/v1/chat/completions'))
    def test_payload(self):
        b=request_body(self.s,self.t,'local-test'); self.assertFalse(b['stream']); self.assertNotIn('tools',b)
    def test_candidate(self): self.assertEqual(len(self.invoke()['candidates']),1)
    def test_redirect(self):
        with self.assertRaises(ValueError): self.invoke(302)
    def test_oversize(self):
        with self.assertRaises(ValueError): self.invoke(raw=b'x'*1000001)
    def test_length(self):
        self.completion['choices'][0]['finish_reason']='length'
        with self.assertRaises(ValueError): self.invoke()
    def test_tool_call(self):
        self.completion['choices'][0]['message']['tool_calls']=[{'id':'x'}]
        with self.assertRaises(ValueError): self.invoke()
    def test_invented(self):
        self.completion['choices'][0]['message']['content']='{"candidates":[{"target":"k","source":"s","excerpt":"99","value":"99"}]}'
        with self.assertRaises(ValueError): self.invoke()
    def test_invalid_port(self):
        with self.assertRaises(ValueError): extract_local(self.s,self.t,'local-test',port=True)
