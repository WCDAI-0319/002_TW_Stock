from pathlib import Path
import argparse, hashlib
from CODE.tw_g.red_event_registry import materialize_twse_close, build_drawdown_events, build_forward_labels

def run(root: Path):
    raw=root/'DATA/raw/tw_g/job48_taiex_close_20260913/twse_mi_5mins_hist'
    out=root/'DATA/derived/tw_g_job48'; out.mkdir(parents=True, exist_ok=True)
    panel=materialize_twse_close(raw); panel_path=out/'taiex_close_2017_2025.csv'; panel.to_csv(panel_path,index=False)
    events=build_drawdown_events(panel.observation_date.tolist(),panel.close.tolist());
    import pandas as pd
    pd.DataFrame(events).to_csv(out/'red_event_registry_2017_2025.csv',index=False)
    build_forward_labels(panel.observation_date.tolist(),panel.close.tolist()).to_csv(out/'red_forward_labels_2017_2025.csv',index=False)
    (out/'close_provenance.json').write_text('{"panel_sha256":"'+hashlib.sha256(panel_path.read_bytes()).hexdigest()+'","raw_files":108,"source_tier":"A"}\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root',default='.');a=p.parse_args();run(Path(a.repo_root))
