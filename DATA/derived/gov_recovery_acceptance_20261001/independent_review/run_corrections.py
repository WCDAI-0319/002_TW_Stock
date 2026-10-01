import sys
sys.dont_write_bytecode=True
import independent_review as m
m.OUT=m.OUT/'corrected-harness';m.OUT.mkdir()
m.check('receipt_race',5,lambda:m.lifecycle('receipt_race'))
m.check('readiness_independent',1,m.readiness_probes)
m.check('relocation_independent',3,m.relocation_probes)
