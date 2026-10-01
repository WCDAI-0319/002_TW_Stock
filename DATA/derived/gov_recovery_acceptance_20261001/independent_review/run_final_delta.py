import sys
sys.dont_write_bytecode=True
import independent_review as m
m.OUT=m.OUT/'final-source-delta';m.OUT.mkdir()
for v in ['main','unreadable','helper_reject','posttransition_ref_race','posttransition_unreadable','receipt_race']:
 m.check(v,5,lambda v=v:m.lifecycle(v))
