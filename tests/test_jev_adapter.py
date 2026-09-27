import json
import unittest
from tools.jev_adapter import JevAdapter, JevUnavailable


class JevAdapterTests(unittest.TestCase):
    def payload(self):
        return {'checkpoint':'MULTI_PATH_NEXT_ACTION','decision_class':'lawful_next_action_ranking',
                'risk_level':'LOW','input_scope':{'choices':{'A':'verify evidence','B':'run matched test'},
                'question':'Which lawful path should be examined next?'},'deterministic_facts':{'data_window':'2017-2025'}}

    def test_real_request_shape_and_typed_dynamic_distribution(self):
        sent=[]
        def transport(request):
            body=json.loads(request.data); sent.append(body)
            return {'model':'jev-1.13.0','answers':{'decision':{'type':'choice','choice':'B',
                    'probabilities':{'A':0.1,'B':0.9,'NEED_MORE_EVIDENCE':0.0},'confidence':0.6}},'usage':{'input_tokens':123}}
        result=JevAdapter(environment={'JEV_API_KEY':'test-secret'},transport=transport)(self.payload())
        self.assertEqual('B',result['result']['choice'])
        self.assertEqual(0.6,result['confidence'])
        self.assertEqual('jev-1.13.0',sent[0]['model'])
        self.assertNotIn('test-secret',json.dumps(sent))
        self.assertEqual('NO',result['service_metadata']['secrets_sent_in_payload'])

    def test_missing_credentials_is_explicit_and_not_a_call(self):
        with self.assertRaisesRegex(JevUnavailable,'CREDENTIALS_UNAVAILABLE'):
            JevAdapter(environment={})(self.payload())

    def test_invalid_typed_response_cannot_become_advice(self):
        def transport(request):
            return {'model':'jev-1.13.0','answers':{'decision':{'type':'choice','choice':'PROMOTE',
                    'probabilities':{'PROMOTE':1},'confidence':1}}}
        with self.assertRaisesRegex(ValueError,'choice schema'):
            JevAdapter(environment={'TYPESAFE_API_KEY':'test-secret'},transport=transport)(self.payload())

    def test_secret_named_fields_are_rejected_before_transport(self):
        payload=self.payload(); payload['input_scope']['api_key']='not-to-send'
        with self.assertRaisesRegex(ValueError,'sensitive'):
            JevAdapter(environment={'TYPESAFE_API_KEY':'test-secret'},transport=lambda r:self.fail('called'))(payload)
