#!/usr/bin/env python3
"""Regenerate the portfolio figures from the versioned aggregate CSVs.

Usage: python tools/generate_visuals.py [--preview-dir DIRECTORY]
Requires matplotlib (and its NumPy dependency). No Splunk access/network.
V2.3 and V2.4 measured figures are archived operator CSV measurements;
V2.4 expected figures are retained as a separate frozen reference.
"""
import argparse
import csv
import hashlib
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np

from validate_v24 import audit, read_rows, compare

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'lab/v2.3/Splunk_Actual_Results.csv'
NEW = ROOT / 'lab/v2.4/SENTINEL-X_V2.4_Expected_Reference.csv'
ACTUAL_CSV = ROOT / 'lab/v2.4/Splunk_Actual_Results.csv'
ACTUAL_SHA = '3eef5d740a901b65fbae1e2189ccd6610880c7e27d7bb8837f688a7d33a2052b'
OUT = ROOT / 'docs/visuals'
OLD_SHA = 'cd5b8fc30b5c229be8a3d04f2e2b46e42fe0b85612906a29bb1a914d54e2785d'
BG, INK, MUTED, GRID = '#ffffff', '#14263b', '#4b6176', '#dce4ec'
BLUE, TEAL, AMBER, CORAL, SLATE = '#286bc1', '#008b82', '#bc790b', '#bd454f', '#7c90a8'
ACTUAL, OFFLINE = '#126f64', '#895c17'
V23 = ['BASELINE', 'CANDIDATE', 'HIGH_ONLY']
V24 = ['BASELINE', 'V23_CANDIDATE', 'V24_TUNED', 'V24_SCOPED', 'HIGH_ONLY']
LABELS = {'BASELINE':'Baseline', 'CANDIDATE':'Candidate', 'V23_CANDIDATE':'V2.3 candidate', 'V24_TUNED':'V2.4 tuned', 'V24_SCOPED':'V2.4 scoped', 'HIGH_ONLY':'High only'}
SHORT_RULES = ['Scheduled task', 'Registry autostart', 'Windows log clearing', 'Security tool tampering', 'Suspicious RDP', 'Network discovery', 'DNS tunneling', 'C2 beaconing', 'Data exfiltration', 'Recovery inhibition', 'Obfuscated execution', 'Office child process', 'HTML application', 'Windows service', 'Credential store', 'System information', 'Account identity', 'Account enumeration', 'Network configuration', 'Network connections', 'Remote service', 'Archive collection', 'Long DNS query', 'Mass file rename', 'Linux permissions']
LEGACY_NAMES = ['Brute force','Password spraying','Account misuse','Suspicious PowerShell','Suspicious LSASS access']
METRICS = ['Precision','Recall','F1_Score']
METRIC_LABEL = {'Precision':'Precision','Recall':'Recall','F1_Score':'F1 score','FPR':'False-positive rate'}
METRIC_COLORS = [BLUE, TEAL, AMBER, CORAL]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.labelcolor':INK,'axes.edgecolor':GRID,'xtick.color':MUTED,'ytick.color':MUTED,'text.color':INK,'figure.facecolor':BG,'axes.facecolor':BG,'svg.fonttype':'none','svg.hashsalt':'sentinel-x-v24-visual-analytics'})


def pct(n,d): return 100*n/d if d else np.nan

def aggregate(rows,scope,strategy):
    selected=[r for r in rows if r['scope']==scope and r['strategy']==strategy]
    if len(selected)!=25: raise ValueError(f'Expected 25 rows for {scope}/{strategy}, got {len(selected)}')
    counts={k:sum(int(r[k]) for r in selected) for k in ('TP','TN','FP','FN')}
    tp,tn,fp,fn=(counts[k] for k in ('TP','TN','FP','FN'))
    return {**counts,'n':tp+tn+fp+fn,'cross_rule_FP':sum(int(r.get('cross_rule_FP',0) or 0) for r in selected),'Precision':pct(tp,tp+fp),'Recall':pct(tp,tp+fn),'F1_Score':pct(2*tp,2*tp+fp+fn),'FPR':pct(fp,fp+tn)}


def frame(title,subtitle,actual=False,size=(12,7.2),footer=None):
    fig=plt.figure(figsize=size,facecolor=BG)
    status=('MEASURED SPLUNK EXPORT  /  V2.4' if actual=='V2.4' else 'MEASURED SPLUNK EXPORT  /  V2.3') if actual else 'OFFLINE EXPECTED REFERENCE  /  V2.4 — NOT SPLUNK MEASUREMENTS'
    fig.text(.055,.965,status,ha='left',va='top',fontsize=10,color=ACTUAL if actual else OFFLINE,fontweight='bold')
    fig.text(.055,.915,title,ha='left',va='top',fontsize=23,fontweight='bold',color=INK)
    fig.text(.055,.855,subtitle,ha='left',va='top',fontsize=10.4,color=MUTED,linespacing=1.35)
    if footer: fig.text(.055,.045,footer,ha='left',va='bottom',fontsize=9,color=MUTED,linespacing=1.3)
    return fig


def format_percent(ax,axis='y'):
    if axis=='y':
        ax.set_ylim(0,110); ax.set_yticks(np.arange(0,101,20)); ax.set_yticklabels([f'{v}%' for v in range(0,101,20)])
        ax.grid(axis='y',color=GRID,linewidth=.7); ax.spines[['top','right','left']].set_visible(False); ax.tick_params(axis='y',length=0)
    else:
        ax.set_xlim(0,110); ax.set_xticks(np.arange(0,101,20)); ax.set_xticklabels([f'{v}%' for v in range(0,101,20)])
        ax.grid(axis='x',color=GRID,linewidth=.7); ax.spines[['top','right','bottom','left']].set_visible(False); ax.tick_params(length=0)
    ax.set_axisbelow(True)


def label_bars(ax,bars,values,fmt=lambda n:f'{n:.1f}%',horizontal=False,fontsize=9):
    for bar,v in zip(bars,values):
        if not np.isfinite(v): continue
        if horizontal: ax.text(v+1,bar.get_y()+bar.get_height()/2,fmt(v),ha='left',va='center',fontsize=fontsize,color=INK)
        else: ax.text(bar.get_x()+bar.get_width()/2,v+1.5,fmt(v),ha='center',va='bottom',fontsize=fontsize,color=INK)


def save(fig,filename,preview_dir):
    path=OUT/filename
    fig.savefig(path,format='svg',facecolor=BG,metadata={'Date':None,'Creator':'SENTINEL-X Visual Analytics'})
    if preview_dir: fig.savefig(preview_dir/(path.stem+'.png'),dpi=120,facecolor=BG)
    plt.close(fig)
    print(path.relative_to(ROOT))


def grouped(fig,ax,groups,rows,metrics):
    x=np.arange(len(groups)); width=.76/len(metrics)
    for j,key in enumerate(metrics):
        vals=[r[key] for r in rows]
        bars=ax.bar(x+(j-(len(metrics)-1)/2)*width,vals,width,color=METRIC_COLORS[j],label=METRIC_LABEL[key],zorder=3)
        label_bars(ax,bars,vals,fontsize=8.5)
    ax.set_xticks(x,groups); ax.tick_params(axis='x',length=0,pad=12); format_percent(ax)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.005),ncol=len(metrics),frameon=False,fontsize=10)


def legacy_plot(old,preview,measured=False):
    scope='LEGACY_1000' if measured else 'EXISTING_1000'
    version='V2.4' if measured else 'V2.3'
    legacy=sorted([r for r in old if r['scope']==scope],key=lambda r:r['rule_id'])
    fig=frame('Five legacy detection rules — regression performance',f'{version} operator-exported evidence • each rule evaluated against the same 1,000-event lookup.',version,(12,7.6),f'Source: {version} actual CSV, {scope} / REGRESSION. Rule-level event measurements are not pooled with episode tests.')
    ax=fig.add_axes([.25,.25,.58,.49]); x=np.arange(5); h=.21
    for k,key in enumerate(METRICS):
        vals=[float(r[key]) for r in legacy]; bars=ax.barh(x+(k-1)*h,vals,h,color=METRIC_COLORS[k],label=METRIC_LABEL[key],zorder=2);label_bars(ax,bars,vals,horizontal=True,fontsize=9)
    format_percent(ax,'x');ax.set_yticks(x,[f'{r["rule_id"]}  {n}' for r,n in zip(legacy,LEGACY_NAMES)]);ax.invert_yaxis();ax.legend(loc='lower center',bbox_to_anchor=(.5,1.025),ncol=3,frameon=False)
    ax2=fig.add_axes([.855,.25,.12,.49]);ax2.set_xlim(0,2);ax2.set_ylim(ax.get_ylim());ax2.axis('off');ax2.text(.3,1.05,'FP',transform=ax2.transAxes,ha='center',weight='bold',color=CORAL);ax2.text(.75,1.05,'FN',transform=ax2.transAxes,ha='center',weight='bold',color=AMBER)
    for i,r in enumerate(legacy): ax2.text(.6,i,r['FP'],ha='center',va='center',fontsize=14,color=CORAL,fontweight='bold');ax2.text(1.5,i,r['FN'],ha='center',va='center',fontsize=14,color=AMBER,fontweight='bold')
    save(fig,'01-v24-measured-legacy.svg' if measured else '01-v23-measured-legacy.svg',preview)


def strategy_actual(old,preview):
    rows=[aggregate(old,'all',s) for s in V23]
    assert all(r['n']==435 for r in rows)
    fig=frame('V2.3 strategy performance — 435 fixture cases','Micro-averaged classification metrics across 25 rule suites; each strategy evaluates the same cases.',True,(12,7.6),'Source: V2.3 actual CSV, all scope. FPR = FP / (FP + TN); the five legacy event rows are excluded.')
    ax=fig.add_axes([.09,.21,.87,.49]); grouped(fig,ax,[LABELS[s] for s in V23],rows,METRICS+['FPR'])
    save(fig,'02-v23-measured-strategies.svg',preview)


def strategy_expected(new,preview,measured=False):
    rows=[aggregate(new,'INTEGRATED_ALL',s) for s in V24]
    assert all(r['n']==11875 for r in rows)
    fig=frame('V2.4 strategy trade-offs — integrated episodes','25 rules × 475 episodes = 11,875 rule–episode decisions per strategy. Micro-averaged '+('measured' if measured else 'expected')+' metrics.','V2.4' if measured else False,(13.5,8),('Source: V2.4 actual CSV,' if measured else 'Source: V2.4 expected CSV,') + ' INTEGRATED_ALL. FPR is diluted by the many cross-rule negatives; see alert counts separately.')
    ax=fig.add_axes([.08,.38,.88,.34]);grouped(fig,ax,[LABELS[s] for s in V24],rows,METRICS)
    ax2=fig.add_axes([.08,.135,.88,.12]); vals=[r['FPR'] for r in rows]; x=np.arange(5); bars=ax2.bar(x,vals,.48,color=SLATE,zorder=3)
    ax2.set_ylim(0,max(vals)*1.5);ax2.set_xlim(ax.get_xlim());ax2.set_xticks(x,[]);ax2.spines[['top','right','left']].set_visible(False);ax2.set_yticks([0,1]);ax2.set_yticklabels(['0%','1%']);ax2.tick_params(length=0);ax2.grid(axis='y',color=GRID,linewidth=.7);ax2.set_axisbelow(True);ax2.set_title('Integrated false-positive rate (separate scale)',loc='left',fontsize=10,fontweight='bold',pad=8)
    for b,v in zip(bars,vals):ax2.text(b.get_x()+b.get_width()/2,v+.05,f'{v:.2f}%',ha='center',va='bottom',fontsize=10)
    save(fig,'03-v24-expected-strategies.svg'.replace('expected','measured') if measured else '03-v24-expected-strategies.svg',preview)


def errors_expected(new,preview,measured=False):
    rows=[aggregate(new,'INTEGRATED_ALL',s) for s in V24]
    fig=frame('Alert quality — false positives and missed detections','False positives split by whether the alert belongs to the intended rule suite. Counts use the same integrated episodes.','V2.4' if measured else False,(12,7.6),('Source: V2.4 actual CSV,' if measured else 'Source: V2.4 expected CSV,') + ' INTEGRATED_ALL. Cross-rule alerts use strict synthetic labels; plausible overlaps require analyst review.')
    ax=fig.add_axes([.09,.20,.87,.49]); x=np.arange(5);w=.31; cross=np.array([r['cross_rule_FP'] for r in rows]); fp=np.array([r['FP'] for r in rows]); fn=np.array([r['FN'] for r in rows]); within=fp-cross
    b1=ax.bar(x-w/2,within,w,color=CORAL,label='FP within intended suite',zorder=3);b2=ax.bar(x-w/2,cross,w,bottom=within,color=SLATE,label='FP outside intended suite',zorder=3);b3=ax.bar(x+w/2,fn,w,color=AMBER,label='False negatives',zorder=3)
    for i in range(len(x)):
        ax.text(x[i]-w/2,fp[i]+4,f'FP {fp[i]}',ha='center',va='bottom',fontsize=10,weight='bold');ax.text(x[i]+w/2,fn[i]+4,f'FN {fn[i]}',ha='center',va='bottom',fontsize=10,weight='bold')
        if cross[i]>0:ax.text(x[i]-w/2,within[i]+cross[i]/2,str(cross[i]),ha='center',va='center',color='white' if cross[i]>15 else INK,fontsize=10,weight='bold')
    ax.set_ylim(0,max((*fp,*fn))*1.22);ax.set_xticks(x,[LABELS[s] for s in V24]);ax.set_ylabel('Count');ax.set_axisbelow(True);ax.grid(axis='y',color=GRID,linewidth=.7);ax.spines[['top','right','left']].set_visible(False);ax.tick_params(length=0,pad=8);ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=3,frameon=False,fontsize=10)
    save(fig,'04-v24-expected-errors.svg'.replace('expected','measured') if measured else '04-v24-expected-errors.svg',preview)


def scope_expected(new,preview,measured=False):
    all_rows=[aggregate(new,'INTEGRATED_ALL',s) for s in V24]; challenge=[aggregate(new,'INTEGRATED_CHALLENGE',s) for s in V24]
    fig=frame('Challenge performance — does the gain hold?','F1 score for all integrated episodes vs the challenge subset. Both groups are synthetic and overlap.','V2.4' if measured else False,(12,7.6),('Source: V2.4 actual CSV.' if measured else 'Source: V2.4 expected CSV.') + ' All = 475 episodes; challenge = 275 episodes; both evaluated by 25 rules. Not an independent holdout.')
    ax=fig.add_axes([.09,.22,.87,.49]);x=np.arange(5);w=.32
    for offset,rows,color,label in [(-w/2,all_rows,BLUE,'Integrated all'),(w/2,challenge,TEAL,'Integrated challenge')]:
        vals=[r['F1_Score'] for r in rows]; bars=ax.bar(x+offset,vals,w,color=color,label=label,zorder=3);label_bars(ax,bars,vals)
    ax.set_xticks(x,[LABELS[s] for s in V24]);format_percent(ax);ax.tick_params(axis='x',length=0,pad=9);ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,frameon=False)
    save(fig,'05-v24-expected-challenge.svg'.replace('expected','measured') if measured else '05-v24-expected-challenge.svg',preview)


def rule_heatmap(new,preview,measured=False):
    idx={(r['rule_id'],r['scope'],r['strategy']):r for r in new}
    vals=np.array([[float(idx[(f'SX{n:03}','INTEGRATED_ALL',s)]['F1_Score']) if idx[(f'SX{n:03}','INTEGRATED_ALL',s)]['F1_Score'] else np.nan for s in V24] for n in range(6,31)])
    fig=frame('Detection-level F1 heatmap — all integrated episodes','25 detection families • 5 strategies • each cell is the F1 score for one rule at the all-episode scope.','V2.4' if measured else False,(12,13.3),('Source: V2.4 actual CSV,' if measured else 'Source: V2.4 expected CSV,') + ' INTEGRATED_ALL. Bold = highest row F1; — = undefined. '+('Operator-supplied export matched oracle.' if measured else 'No verified V2.4 SPL execution.'))
    ax=fig.add_axes([.32,.10,.61,.68]);cmap=mcolors.LinearSegmentedColormap.from_list('f1',['#f5e3dd','#e8eef5','#7dbeb9','#087b78']);cmap.set_bad('#eef2f5');im=ax.imshow(vals,aspect='auto',cmap=cmap,vmin=0,vmax=100)
    ax.set_yticks(range(25),[f'SX{n:03}  {label}' for n,label in zip(range(6,31),SHORT_RULES)]);ax.set_xticks(range(5),[LABELS[s] for s in V24]);ax.xaxis.tick_top();ax.tick_params(axis='both',length=0,pad=10,labelsize=10)
    for i in range(25):
        for j in range(5):
            v=vals[i,j];ax.text(j,i,f'{v:.1f}' if np.isfinite(v) else '—',ha='center',va='center',fontsize=10,color='white' if v>=87 else INK,fontweight='bold' if np.isfinite(v) and v==np.nanmax(vals[i]) else 'normal')
    ax.set_xticks(np.arange(-.5,5,1),minor=True);ax.set_yticks(np.arange(-.5,25,1),minor=True);ax.grid(which='minor',color='white',linewidth=1.1);ax.tick_params(which='minor',length=0);ax.spines[:].set_visible(False)
    cax=fig.add_axes([.32,.076,.61,.012]);cb=fig.colorbar(im,cax=cax,orientation='horizontal',ticks=[0,25,50,75,100]);cb.set_ticklabels(['0%','25%','50%','75%','100%']);cb.outline.set_visible(False);cb.ax.tick_params(labelsize=9,length=0)
    save(fig,'06-v24-expected-rule-heatmap.svg'.replace('expected','measured') if measured else '06-v24-expected-rule-heatmap.svg',preview)


def confusion_expected(new,preview,measured=False):
    scopes=['INTEGRATED_ALL','INTEGRATED_CHALLENGE']; titles=['All integrated episodes','Challenge subset']
    fig=frame('V2.4 scoped — '+('measured' if measured else 'expected')+' confusion matrices','Counts and percentages normalized by actual class, showing alert outcomes without hiding rare positives.','V2.4' if measured else False,(12,7.6),('Source: V2.4 actual CSV,' if measured else 'Source: V2.4 expected CSV,') + ' V24_SCOPED strategy. Class-conditional percentages use each actual row as denominator.')
    cmap=mcolors.LinearSegmentedColormap.from_list('matrix',['#f0f5f8','#087b78'])
    for j,(scope,title) in enumerate(zip(scopes,titles)):
        r=aggregate(new,scope,'V24_SCOPED');mat=np.array([[r['TN'],r['FP']],[r['FN'],r['TP']]]);norm=mat/mat.sum(axis=1,keepdims=True)*100
        ax=fig.add_axes([.12+j*.47,.24,.34,.43]);ax.imshow(norm,cmap=cmap,vmin=0,vmax=100,aspect='auto');ax.set_title(f'{title}\n{r["n"]:,} decisions',fontsize=12,fontweight='bold',pad=12);ax.set_xticks([0,1],['No alert','Alert']);ax.set_yticks([0,1],['Negative','Positive']);ax.set_xlabel('Predicted',labelpad=9);ax.set_ylabel('Actual',labelpad=9);ax.tick_params(length=0,pad=6);ax.spines[:].set_visible(False)
        for (i,k),lab in np.ndenumerate(np.array([['TN','FP'],['FN','TP']])):
            color='white' if norm[i,k]>=65 else INK
            ax.text(k,i-.12,f'{lab}  {mat[i,k]:,}',ha='center',va='center',fontsize=15,fontweight='bold',color=color);ax.text(k,i+.15,f'{norm[i,k]:.2f}% of class',ha='center',va='center',fontsize=10,color=color)
        ax.set_xticks([-.5,.5,1.5],minor=True);ax.set_yticks([-.5,.5,1.5],minor=True);ax.grid(which='minor',color='white',linewidth=2);ax.tick_params(which='minor',length=0)
    save(fig,'07-v24-expected-confusion.svg'.replace('expected','measured') if measured else '07-v24-expected-confusion.svg',preview)


def challenge_rules(new,preview,measured=False):
    selections=sorted([r for r in new if r['scope']=='SUITE_CHALLENGE' and r['strategy']=='V24_SCOPED'],key=lambda r:r['rule_id'])
    fig=frame('Scoped strategy — rule-specific challenge diagnostics','11 intended-suite challenge episodes per rule. Compare precision, recall and F1 alongside raw FP / FN counts.','V2.4' if measured else False,(12,13.3),('Source: V2.4 actual CSV,' if measured else 'Source: V2.4 expected CSV,') + ' SUITE_CHALLENGE / V24_SCOPED. Small sample sizes make each error consequential; not integrated cross-rule FP.')
    ax=fig.add_axes([.32,.10,.44,.68]); vals=np.array([[float(r[k]) if r[k] else np.nan for k in METRICS] for r in selections]);cmap=mcolors.LinearSegmentedColormap.from_list('diag',['#f5e3dd','#e8eef5','#7dbeb9','#087b78']);cmap.set_bad('#eef2f5');im=ax.imshow(vals,aspect='auto',cmap=cmap,vmin=0,vmax=100)
    for i,r in enumerate(selections):
        for j in range(3):
            v=vals[i,j]; ax.text(j,i,f'{v:.1f}' if np.isfinite(v) else '—',ha='center',va='center',fontsize=10,color='white' if v>=87 else INK)
    ax.set_yticks(range(25),[f'{r["rule_id"]}  {n}' for r,n in zip(selections,SHORT_RULES)]);ax.set_xticks(range(3),['Precision','Recall','F1 score']);ax.xaxis.tick_top();ax.tick_params(length=0,pad=10,labelsize=10);ax.set_xticks(np.arange(-.5,3,1),minor=True);ax.set_yticks(np.arange(-.5,25,1),minor=True);ax.grid(which='minor',color='white',linewidth=1.1);ax.tick_params(which='minor',length=0);ax.spines[:].set_visible(False)
    ax2=fig.add_axes([.79,.10,.17,.68]);ax2.set_ylim(ax.get_ylim());ax2.set_xlim(0,2);ax2.axis('off');ax2.text(.25,1.015,'FP',transform=ax2.transAxes,ha='center',weight='bold',color=CORAL);ax2.text(.75,1.015,'FN',transform=ax2.transAxes,ha='center',weight='bold',color=AMBER)
    for i,r in enumerate(selections):
        if i%2==0:ax2.axhspan(i-.5,i+.5,color='#f2f5f8')
        ax2.text(.5,i,r['FP'],ha='center',va='center',color=CORAL,fontsize=12,weight='bold');ax2.text(1.5,i,r['FN'],ha='center',va='center',color=AMBER,fontsize=12,weight='bold')
    cax=fig.add_axes([.32,.076,.44,.012]);cb=fig.colorbar(im,cax=cax,orientation='horizontal',ticks=[0,25,50,75,100]);cb.set_ticklabels(['0%','25%','50%','75%','100%']);cb.outline.set_visible(False);cb.ax.tick_params(labelsize=9,length=0)
    save(fig,'08-v24-expected-rule-challenge.svg'.replace('expected','measured') if measured else '08-v24-expected-rule-challenge.svg',preview)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--preview-dir',type=Path);args=parser.parse_args()
    if hashlib.sha256(OLD.read_bytes()).hexdigest()!=OLD_SHA: raise ValueError('Historical CSV checksum mismatch')
    if errors:=audit(read_rows(NEW)): raise ValueError('V2.4 oracle failed audit: '+str(errors[:5]))
    with OLD.open(newline='',encoding='utf-8-sig') as f: old=list(csv.DictReader(f))
    with NEW.open(newline='',encoding='utf-8-sig') as f: new=list(csv.DictReader(f))
    if len(old)!=230 or len(new)!=630: raise ValueError('Wrong source row count')
    OUT.mkdir(parents=True,exist_ok=True)
    if args.preview_dir: args.preview_dir.mkdir(parents=True,exist_ok=True)
    legacy_plot(old,args.preview_dir);strategy_actual(old,args.preview_dir);strategy_expected(new,args.preview_dir);errors_expected(new,args.preview_dir);scope_expected(new,args.preview_dir);rule_heatmap(new,args.preview_dir);confusion_expected(new,args.preview_dir);challenge_rules(new,args.preview_dir)
    if ACTUAL_CSV.exists():
        if hashlib.sha256(ACTUAL_CSV.read_bytes()).hexdigest()!=ACTUAL_SHA: raise ValueError('V2.4 actual CSV checksum mismatch')
        observed=read_rows(ACTUAL_CSV); expected=read_rows(NEW)
        if errors:=audit(observed)+compare(expected,observed): raise ValueError('V2.4 actual CSV validation failed: '+str(errors[:5]))
        with ACTUAL_CSV.open(newline='',encoding='utf-8-sig') as f: measured=list(csv.DictReader(f))
        if len(measured)!=630: raise ValueError('Wrong actual source row count')
        legacy_plot(measured,args.preview_dir,True)
        for chart in (strategy_expected,errors_expected,scope_expected,rule_heatmap,confusion_expected,challenge_rules): chart(measured,args.preview_dir,True)


if __name__=='__main__': main()
