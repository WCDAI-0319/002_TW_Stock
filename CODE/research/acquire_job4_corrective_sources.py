"""Bounded official-source rescue; raw bytes local only, metadata durable."""
import hashlib
import io
import json
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT=Path('DATA/derived/job4_corrective_gcond_jev_20260927')
RAW=Path('DATA/raw/job4_corrective_20260927')

def main():
    RAW.mkdir(parents=True,exist_ok=True);ROOT.mkdir(parents=True,exist_ok=True)
    jobs=[]
    for series in ('DRTSCILM','DRTSCIS'):
        params={'form[units]':'lin','form[obs_start_date]':'2010-01-01','form[obs_end_date]':'2025-12-31',
                'form[entered_vintage_dates]':'2025-12-31','form[file_type]':'4',
                'form[file_format]':'csv','form[download_data]':''}
        jobs.append((series,'https://alfred.stlouisfed.org/series/downloaddata?seid='+series,
                     urllib.parse.urlencode(params).encode(),series+'_initial_release_2010_2025.zip','zip'))
    jobs += [('AAII','https://www.aaii.com/files/surveys/sentiment.xls',None,'aaii_sentiment.xls','xls'),
             ('CAPE','https://www.econ.yale.edu/~shiller/data/ie_data.xls',None,'shiller_ie_data.xls','xls')]
    records=[]
    for name,url,data,filename,kind in jobs:
        record={'source':name,'url':url,'requested_historical_end':'2025-12-31','status':'UNAVAILABLE'}
        try:
            req=urllib.request.Request(url,data=data,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=25) as response:
                payload=response.read();content_type=response.headers.get('Content-Type','')
            if kind=='zip':
                with zipfile.ZipFile(io.BytesIO(payload)) as z:
                    if not any(n.endswith('_initial_release_only.csv') for n in z.namelist()):
                        raise ValueError('NOT_INITIAL_RELEASE_ARCHIVE')
            elif not (payload.startswith(bytes.fromhex('D0CF11E0')) or payload.startswith(b'PK')):
                raise ValueError('NOT_SPREADSHEET_BYTES')
            path=RAW/filename;path.write_bytes(payload)
            record.update(status='BYTES_ACQUIRED_NOT_YET_PIT_ACCEPTED',path=path.as_posix(),
                          sha256=hashlib.sha256(payload).hexdigest(),bytes=len(payload),content_type=content_type)
        except Exception as error:
            record['failure_class']=type(error).__name__
            if hasattr(error,'code'): record['http_status']=error.code
        records.append(record);print(json.dumps(record),flush=True)
    (ROOT/'source_acquisition_attempts.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
