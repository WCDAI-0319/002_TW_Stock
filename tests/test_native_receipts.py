"""Current host receipt correlation; fixtures are synthetic and never spawn agents."""
import copy
import unittest
from tests import test_routing_plan as fixtures
import dispatch as d


class NativeReceiptTests(unittest.TestCase):
    def receipt(self, *, followup=False, response=True, completed=True):
        fixture = fixtures.NativeCallTests()
        agent_id = '/root/native-child'
        opts = {}
        if followup:
            opts['existing_agent'] = dict(agent_id=agent_id, status='completed', saved=True,
                context_fit=True, requested_configuration=dict(profile='LUNA_MEDIUM',
                model='gpt-6-luna', reasoning='medium'))
        packet = fixture.packet(**opts)
        tool = 'collaboration.followup_task' if followup else 'collaboration.spawn_agent'
        call = d.prepare_native_call(packet, fixture.schema(tool))
        value = dict(task_id=packet['task_id'], subtask_id=packet['subtask_id'],
            packet_sha256=packet['packet_sha256'], native_call_sha256=call['native_call_sha256'],
            native_tool=tool, agent_id=agent_id, status='completed' if completed else 'accepted',
            report='Exact scoped findings' if completed else '',
            native_response=({'task_name':agent_id} if response else None),
            response_evidence_ref='SYNTHETIC/followup-tool-result')
        if completed:
            value.update(completion_event=dict(type='FINAL_ANSWER', sender=agent_id,
                payload=value['report']), completion_evidence_ref='SYNTHETIC/completion-event-1')
        return packet, call, value

    def test_followup_without_echoed_target_uses_real_call_and_completion(self):
        for response in [True, False]:
            with self.subTest(response=response):
                p,c,r = self.receipt(followup=True, response=response)
                before = copy.deepcopy(r)
                result = d.integrate_subtask(p,r,native_call=c)
                self.assertTrue(result['native_admitted'])
                self.assertTrue(result['completed'])
                self.assertTrue(result['completion_verified'])
                self.assertEqual(r,before)

    def test_empty_followup_return_alone_does_not_claim_admission(self):
        p,c,r = self.receipt(followup=True,response=False,completed=False)
        result = d.integrate_subtask(p,r,native_call=c)
        self.assertFalse(result['native_admitted'])
        self.assertFalse(result['native_work_started'])
        self.assertFalse(result['completed'])

    def test_spawn_completion_requires_actual_response_and_completion_event(self):
        p,c,r = self.receipt()
        result = d.integrate_subtask(p,r,native_call=c)
        self.assertTrue(result['completion_verified'])
        r['native_response'] = None
        with self.assertRaisesRegex(ValueError,'NATIVE_RESPONSE'):
            d.integrate_subtask(p,r,native_call=c)

    def test_status_and_nonempty_report_cannot_fabricate_completion(self):
        p,c,r = self.receipt()
        r.pop('completion_event')
        with self.assertRaisesRegex(ValueError,'NATIVE_COMPLETION'):
            d.integrate_subtask(p,r,native_call=c)

    def test_wrong_sender_nonfinal_event_report_mismatch_and_missing_reference_rejected(self):
        p,c,r = self.receipt(followup=True,response=False)
        for event in [dict(r['completion_event'],sender='/root/foreign'),
                      dict(r['completion_event'],type='MESSAGE'),
                      dict(r['completion_event'],payload='different report'),
                      dict(r['completion_event'],payload='')]:
            with self.subTest(event=event), self.assertRaisesRegex(ValueError,'NATIVE_COMPLETION'):
                d.integrate_subtask(p,dict(r,completion_event=event),native_call=c)
        with self.assertRaisesRegex(ValueError,'NATIVE_COMPLETION'):
            d.integrate_subtask(p,dict(r,completion_evidence_ref=''),native_call=c)

    def test_followup_echoed_foreign_identity_and_error_never_pass(self):
        p,c,r = self.receipt(followup=True)
        for response in [dict(target='/root/foreign'),dict(task_name='/root/foreign'),
                         dict(error='not admitted')]:
            with self.subTest(response=response), self.assertRaisesRegex(ValueError,'NATIVE_RESPONSE'):
                d.integrate_subtask(p,dict(r,native_response=response),native_call=c)
        with self.assertRaisesRegex(ValueError,'NATIVE_RESPONSE_IDENTITY'):
            d.integrate_subtask(p,dict(r,agent_id='/root/foreign'),native_call=c)

    def test_duplicate_completion_rejected_without_mutating_consumed_list(self):
        p,c,r = self.receipt(followup=True,response=False)
        result = d.integrate_subtask(p,r,native_call=c)
        consumed = [result['completion_event_sha256']]
        with self.assertRaisesRegex(ValueError,'NATIVE_COMPLETION_DUPLICATE'):
            d.integrate_subtask(p,r,native_call=c,consumed_events=consumed)
        modified = dict(r, completion_event=dict(r['completion_event'], turn_id='caller-alias'))
        with self.assertRaisesRegex(ValueError,'NATIVE_COMPLETION_DUPLICATE'):
            d.integrate_subtask(p,modified,native_call=c,consumed_events=consumed)
        self.assertEqual(consumed,[result['completion_event_sha256']])

    def test_old_event_cannot_be_reused_on_next_same_agent_call(self):
        p,c,r = self.receipt(followup=True,response=False)
        result = d.integrate_subtask(p,r,native_call=c)
        newer = copy.deepcopy(p)
        newer['objective'] += ' next independently scoped increment'
        newer['packet_sha256'] = d._digest({k:v for k,v in newer.items() if k!='packet_sha256'})
        call = d.prepare_native_call(newer,fixtures.NativeCallTests().schema('collaboration.followup_task'))
        receipt = dict(r,packet_sha256=newer['packet_sha256'],native_call_sha256=call['native_call_sha256'])
        with self.assertRaisesRegex(ValueError,'NATIVE_COMPLETION_DUPLICATE'):
            d.integrate_subtask(newer,receipt,native_call=call,
                consumed_events=[result['completion_event_sha256']])

    def test_distinct_native_completion_can_repeat_the_same_report(self):
        p,c,r = self.receipt(followup=True,response=False)
        first = d.integrate_subtask(p,r,native_call=c)
        newer = copy.deepcopy(p)
        newer['objective'] += ' next independently scoped increment'
        newer['packet_sha256'] = d._digest({k:v for k,v in newer.items() if k!='packet_sha256'})
        call = d.prepare_native_call(newer,fixtures.NativeCallTests().schema('collaboration.followup_task'))
        receipt = dict(r,packet_sha256=newer['packet_sha256'],native_call_sha256=call['native_call_sha256'],
                       completion_evidence_ref='SYNTHETIC/completion-event-2')
        second = d.integrate_subtask(newer,receipt,native_call=call,
                                     consumed_events=[first['completion_event_sha256']])
        self.assertTrue(second['completion_verified'])
        self.assertNotEqual(first['completion_event_sha256'],second['completion_event_sha256'])

    def test_historical_unbound_receipt_is_explicitly_not_current_verified_completion(self):
        p,c,r = self.receipt()
        r.pop('completion_event');r.pop('completion_evidence_ref')
        result = d.integrate_subtask(p,r)
        self.assertTrue(result['completed'])
        self.assertFalse(result['completion_verified'])
        self.assertEqual(result['evidence_mode'],'LEGACY_UNBOUND')
