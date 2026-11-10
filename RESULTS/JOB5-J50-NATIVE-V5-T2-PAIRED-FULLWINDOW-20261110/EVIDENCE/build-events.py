from pathlib import Path
from collections import defaultdict, Counter
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
import json,gzip
from CODE.job5.overall_baseline import event_rows
from CODE.job5.overall_corporate_sources import table,dt

root=Path("DATA/local/job5-native-v5-t2-paired-fullwindow")
overall=Path("DATA/local/job5-overall-market")
task=Path("RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110/EVIDENCE")
sources={}
events=defaultdict(dict)
filings=defaultdict(list)
def load(p):
 raw=p.read_bytes()
 sources[p.name]={"path":p.as_posix(),"sha256":sha256(raw).hexdigest()}
 return raw
def num(v):
 return D(v.strip().replace(",","") or "0")
def emit(path,obj):
 path.write_bytes((json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())
for y in range(2017,2026):
 tw=(root if y<2021 else overall)/f"twse-events-{y}.json"
 old={2019:Path("DATA/local/job5-causal-industry"),2020:Path("DATA/local/job5-bounded-continuity")}
 otc=old.get(y,root if y<2021 else overall)/f"otc-events-{y}.json"
 for p,otcflag in ((tw,False),(otc,True)):
  raw=json.loads(load(p))
  count=0
  for day,code,e in event_rows(raw,otcflag):
   if not day.startswith(str(y)):
    raise ValueError((p,day,code))
   if code in events[day]:
    raise ValueError((p,day,code))
   events[day][code]=e | {"source":p.name}
   count+=1
  sources[p.name]["event_rows"]=count
 for market in ("sii","otc"):
  p=(root if y<2021 else overall)/f"mops-{market}-{y}.html"
  t=table(load(p));sources[p.name]["table_rows"]=len(t)
  for row in t:
   if len(row) not in (18,19) or not row[0].isdigit():
    continue
   code=row[0]; filing=dt(row[-3])
   if not filing:continue
   try:
    cash=num(row[7])+num(row[8]);stock=num(row[4])+num(row[5]);paid=num(row[13])
    face=num(row[-1].split("幣",1)[-1].split("元",1)[0])
   except (InvalidOperation,IndexError):continue
   ex_cash,ex_stock=dt(row[10]),dt(row[6])
   for day in {ex_cash,ex_stock}-{None}:
    if filing>=day:continue
    filings[day,code].append((filing,row[-2],cash if day==ex_cash else D(0),stock/face if day==ex_stock else D(0),
                             paid if day==ex_stock else D(0),dt(row[11]),face,p.name,row))
stock_sources={
 ("2017-08-29","2640"):{"delivery":"2017-10-20","tdcc":"stock2640.html",
    "fraction_doc":"2017_2640_20170609F02.pdf","fraction_locator":"PDF p.12, face cash in lieu, half-up, same ordinary stock.",
    "fraction_round":"HALF_UP"},
 ("2017-08-16","2049"):{"delivery":"2017-09-20","tdcc":"stock2049.html",
    "fraction_doc":"https://www.hiwin.tw/uploadfiles/file/important_info/1060731%20Announces%20the%20ex-dividend%20and%20ex-rights.pdf",
    "fraction_locator":"2017 AGM minutes p.2, cash at face, round down to whole NTD. Annual report printed p.45, cash/stock dividend distribution completed 08-31 and new issuance 09-20. Notice dates cash dividend 08-31. These do not identify the fractional remittance date."},
 ("2017-07-31","8929"):{"delivery":"2017-09-04","tdcc":"stock8929.html",
    "fraction_doc":"2017_8929_20170623F02.pdf","fraction_locator":"PDF pp.9,37; face cash in lieu, half-up to whole NTD; same ordinary stock.",
    "fraction_round":"HALF_UP"},
 ("2017-08-03","6269"):{"delivery":"2017-09-20","tdcc":"stock6269.html",
    "fraction_doc":"2017_6269_20170622F02.pdf","fraction_locator":"PDF p.12, record-date ordinary stock, face-linked residual cash to whole NTD."},
 ("2017-08-28","4502"):{"delivery":"2017-10-02","tdcc":"stock4502.html",
    "fraction_doc":"2017_4502_20170627F02.pdf","fraction_locator":"PDF p.6, at-par residual cash floored to whole NTD; final ratio comes from exchange and MOPS."},
 ("2017-06-30","4806"):{"delivery":"2017-08-08","tdcc":"stock4806.html",
    "fraction_doc":"2017_4806_20170602F02.pdf","fraction_locator":"PDF page 18, part 4. Face-price cash in lieu; same ordinary shares via book entry."},
 ("2017-07-26","8404"):{"delivery":"2017-08-25","tdcc":"stock8404.html",
    "fraction_doc":"https://kypaiho.com/images/investors/2017handbook.pdf","fraction_locator":"Printed p.5. Five-day aggregation; remainder paid in whole NTD and designated subscriber takes remainder at par.",
    "pay_reference":"https://kypaiho.com/images/investors/2017_Annual.pdf, printed p.51"}}
for pair,info in stock_sources.items():
 rows=table(load(root/info["tdcc"]))
 matching=[r for r in rows if r[0]==pair[1] and r[-1]=="無償配股" and dt(r[2])==info["delivery"]]
 assert len(matching)==1
 info["tdcc_row"]=matching[0]
 if not info["fraction_doc"].startswith("https:"):load(root/info["fraction_doc"])
counts=Counter()
for day, all_events in events.items():
 for code,e in all_events.items():
  candidates=filings.get((day,code),[])
  if not candidates:continue
  if len({(c,s,o,p,f) for _,_,c,s,o,p,f,_,_ in candidates})!=1:
   e["conflicting_filings"]=[r[-1] for r in candidates];continue
  filing,time,c,s,o,pay,face,source,row=max(candidates,key=lambda r:r[:2])
  if o or c and (not pay or pay<day):continue
  otc=e["venue"]=="TPEx"
  if otc and (abs(num(e["cash_rate"])-c)>D(".00001") or abs(num(e["free_per_1000"])/1000-s)>D(".000001") or num(e["subscription_per_1000"])):
   continue
  if c and not s and e["kind"] in {"息","除息"}:
   if not otc and abs(num(e["cash_rate"])-c)>D(".00001"):continue
   delivery=None
   counts["cash"]+=1
  elif s and (day,code) in stock_sources:
   delivery=stock_sources[day,code]["delivery"]
   if not otc and abs((num(e["cum_close"])-c)/(1+s)-num(e["reference"]))>D(".01"):continue
   counts["cash_stock"]+=1
  else:continue
  e["term"]={"cash":str(c),"stock":str(s),"pay":pay,"delivery":delivery,"face":str(face),
             "notice":filing+" "+time,"filing_source":source,"filing_row":row,
             "delivery_and_fraction_source":stock_sources.get((day,code))}
  if stock_sources.get((day,code),{}).get("fraction_round")=="HALF_UP":
   e["term"]["stock"]=str(num(e["free_per_1000"])/1000)
   e["term"]["fraction_round"]="HALF_UP"
for name in ("2049-meeting.pdf","2049-annual.pdf","2049-notice.pdf",
             "mops-notices-2049-08.html","mops-notices-2049-09.html"):
 load(root/name)
events["2017-08-16"]["2049"]["term"].update(fraction_round="FLOOR",fraction_pay=None,
                                           fraction_boundary="2017-08-31")
policy=Path("RESULTS/JOB5-V5-T2-4976-RIGHTS-CONTINUATION-20261109/EVIDENCE/preregistered-rights-policy.json")
load(policy)
events["2017-08-14"]["4976"]["term"]={"kind":"PAID_SUBSCRIPTION","ratio":"0.0759323","strike":"30",
  "from":"2017-08-22","through":"2017-08-28","certificate_listing":"2017-09-06","notice":"2017-08-07 19:00:00",
  "filing_source":policy.name,"tdcc_row":["4976","佳凌","106年09月06日","有償認股"]}
load(root/"stock4976.html")
counts["paid_supported_through_precredit"]=1
data={"last_screened":"2025-12-31","sources":sources,"events":events,"counts":dict(counts)}
raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
(task/"event-batch.json.gz").write_bytes(gzip.compress(raw,mtime=0))
emit(task/"source-coverage.json",{"sources":sources,"admission_counts":dict(counts),
   "event_rows_by_year":{str(y):sum(len(v) for d,v in events.items() if d.startswith(str(y))) for y in range(2017,2026)},
   "event_batch_raw_sha256":sha256(raw).hexdigest(),
   "stock_policy":"Ordinary shares are model-released after confirmed TDCC credit close; real intraday availability unknown. Fraction evidence scoped by issuer. Cash-only requires prior MOPS and exchange agreement."})
for d,c in (("2017-06-20","8279"),("2017-06-22","2748"),("2017-06-30","4806"),("2017-07-26","8404")):
 print(d,c,events[d][c].get("term"))
print(counts,len(raw))
