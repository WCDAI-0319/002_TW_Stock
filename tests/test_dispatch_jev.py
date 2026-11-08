"""Policy trigger regressions; fake transport only, never live API in CI."""
import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from dispatch import route_task as _route_task

def route_task(kind, **kwargs):
    kwargs.setdefault("work_class","L3")
    return _route_task(kind,**kwargs)

class AutoJevTests(unittest.TestCase):
    def test_local_credentials_are_lazy_and_rejected_in_payload(self):
        from tools.dispatch_jev import JevAdapter

        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', {}, clear=True):
            root = Path(directory)
            config = root / 'DATA/local/jev.json'
            config.parent.mkdir(parents=True)
            config.write_text(json.dumps({'credentials_file': '.env'}), encoding='utf-8')
            (root / '.env').write_text('JEV_API_KEY=fixture-local-token\n', encoding='utf-8')
            transport = Mock(side_effect=RuntimeError('offline fixture'))
            adapter = JevAdapter(model='test', transport=transport, repo_root=root)
            choices = {'A': 'first', 'B': 'second'}
            with self.assertRaisesRegex(ValueError, 'sensitive value'):
                adapter.choose({'summary': 'fixture-local-token'}, choices, 'Which?')
            transport.assert_not_called()
            result = adapter.choose({'summary': 'bounded scope'}, choices, 'Which?')
            self.assertEqual('SERVICE_UNAVAILABLE', result['reason'])
            self.assertEqual('Bearer fixture-local-token', transport.call_args.args[0].get_header('Authorization'))
            self.assertIsNone(adapter.environment)

    def adapter(self,choice='SOL_XHIGH'):
        a=Mock();a.choose.return_value={'status':'success','choice':choice};return a
    def test_material_change_has_one_mapped_route_without_api(self):
        a=self.adapter()
        with patch('dispatch.JevAdapter',return_value=a):
            r=route_task('optimize',objective='Integrate RISK and CAPITAL accounting interfaces')
        self.assertEqual(r['profile'],'SOL_HIGH');a.choose.assert_not_called()
        self.assertEqual(r['jev']['reason'],'UNIQUE_ROUTE')
        self.assertIn('material_interface_or_accounting_change',r['jev_triggers'])
        self.assertFalse(r['authorization_changed']);self.assertFalse(r['native_work_started'])
    def test_no_need_and_read_status_skip_no_credential_load(self):
        with patch('dispatch.JevAdapter') as factory:
            for kind,objective in [('research',''),('organize','dispatch status'),('research','Read accounting status only'),('code','Read accounting changes'),('research','Check integrated accounting status'),('code','查詢帳務修改狀態')]:
                r=route_task(kind,objective=objective);self.assertEqual(r['jev']['status'],'not_requested')
            factory.assert_not_called()
    def test_explicit_and_unique_skip(self):
        with patch('dispatch.JevAdapter') as factory:
            a=route_task('research',profile='SOL_HIGH',objective='Modify accounting interface')
            b=route_task('validate',work_class='L4',deep=True,reason='cash interaction',objective='Modify accounting')
            self.assertEqual(a['jev']['reason'],'EXPLICIT_PROFILE');self.assertEqual(b['jev']['reason'],'UNIQUE_ROUTE');factory.assert_not_called()
    def test_failure_and_ineligible_no_retry(self):
        for response in [{'status':'success','choice':'ASTRA_HIGH'},{'status':'unavailable','reason':'HTTP_503'}]:
            a=self.adapter();a.choose.return_value=response
            with patch('dispatch.JevAdapter',return_value=a):r=route_task('code',material_change=True)
            self.assertEqual(r['profile'],'SOL_HIGH');a.choose.assert_not_called()
    def test_unique_route_does_not_load_private_configuration(self):
        with patch('dispatch.JevAdapter') as factory:
            route_task('research',material_change=True,sensitive_inputs={'deliverable':'local'})
            factory.assert_not_called()
    def test_policy_can_disable_auto_trigger(self):
        import dispatch
        runtimes,policy=dispatch._policies();policy['jev']['triggers']=[]
        with patch('dispatch._policies',return_value=(runtimes,policy)),patch('dispatch.JevAdapter') as factory:
            route_task('code',material_change=True);factory.assert_not_called()
