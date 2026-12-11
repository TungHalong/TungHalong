"""Local reference-video survey; never marks source footage approved for reuse."""
import argparse, hashlib, json, math, re, subprocess
from pathlib import Path
from fractions import Fraction
from collections import Counter

def run(args):
    return subprocess.run(args,check=True,capture_output=True,text=True,encoding='utf-8',errors='replace')

def sha256(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def timing_summary(times):
    if len(times)<2 or any(not math.isfinite(t) for t in times):
        raise ValueError('insufficient valid timestamps')
    if any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('non-increasing timestamps')
    deltas=Counter(round((b-a)*1000,1) for a,b in zip(times,times[1:]))
    return {'timestamp_count':len(times),'interval_ms_top':deltas.most_common(10),
            'min_ms':min(deltas),'max_ms':max(deltas),
            'nonuniform_timing_observed':max(deltas)-min(deltas)>1.0}

def review_intervals(rows,duration):
    if not math.isfinite(duration) or duration<=0: raise ValueError('invalid duration')
    last=0.0; total=0.0; one=0.0; two=0.0
    for row in rows:
        a,b,n=row['start_s'],row['end_s'],row['presenters_visible']
        if type(n) is not int or n not in (1,2): raise ValueError('invalid presenter count')
        if not all(math.isfinite(x) for x in (a,b)) or not 0<=last<=a<b<=duration: raise ValueError('invalid interval')
        if row['layout'] not in ('single_left','single_right','dual'): raise ValueError('invalid layout')
        if (row['layout']=='dual') != (n==2): raise ValueError('count/layout mismatch')
        last=b; total+=b-a
        if n==1: one+=b-a
        else: two+=b-a
    return {'reviewed_studio_s':round(total,6),'single_s':round(one,6),'dual_s':round(two,6),
            'reviewed_studio_share_percent':round(total/duration*100,3),
            'max_simultaneous_presenters':max((r['presenters_visible'] for r in rows),default=0),
            'method':'manual visual review around candidate cuts; approximate boundaries'}

def survey(path,review_path):
    path=Path(path).resolve(strict=True)
    meta=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]).stdout)
    v=[s for s in meta['streams'] if s['codec_type']=='video'][0]
    audio=[s for s in meta['streams'] if s['codec_type']=='audio']
    duration=float(meta['format']['duration'])
    stamp=json.loads(run(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)]).stdout)
    times=[float(f['best_effort_timestamp_time']) for f in stamp['frames']]
    reviewed=json.loads(Path(review_path).read_text(encoding='utf-8'))
    actual_hash=sha256(path)
    if reviewed['source_sha256']!=actual_hash: raise ValueError('review belongs to a different video')
    log=run(['ffmpeg','-hide_banner','-nostdin','-i',str(path),'-an','-vf',"scale=320:-1,select='gt(scene,0.24)',showinfo",'-f','null','-']).stderr
    candidates=[float(x) for x in re.findall(r'pts_time:([0-9.]+)',log)]
    return {'version':'0.9.1-reference-survey','source_name':path.name,'source_sha256':actual_hash,
            'usage_status':'REFERENCE_ONLY','production_reuse_approved':False,
            'duration_s':duration,'video':{'width':v['width'],'height':v['height'],'codec':v['codec_name'],'frames':v.get('nb_frames'),'average_fps':float(Fraction(v['avg_frame_rate'])),'nominal_rate':v['r_frame_rate']},
            'audio':[{'codec':s['codec_name'],'sample_rate':s['sample_rate'],'channels':s['channels']} for s in audio],
            'timing':timing_summary(times),'scene_candidate_count':len(candidates),'scene_threshold':0.24,'scene_candidate_times_s':candidates,
            'reviewed_shots':reviewed['shots'],'review_summary':review_intervals(reviewed['shots'],duration),
            'review_notes':reviewed['notes'],'limitations':['cut candidates are not a verified count of shots','manual classification, no person recognition or neural model','source rights and uniform correctness not verified']}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video');parser.add_argument('review');parser.add_argument('output')
    args=parser.parse_args()
    result=survey(args.video,args.review)
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
