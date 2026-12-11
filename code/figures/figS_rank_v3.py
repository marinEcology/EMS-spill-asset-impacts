import numpy as np, pandas as pd, matplotlib as mpl; mpl.use('Agg'); import matplotlib.pyplot as plt
MM=1/25.4; rng=np.random.default_rng(42); NB=10000
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':6,'axes.linewidth':0.5,
 'xtick.major.width':0.5,'ytick.major.width':0.5,'xtick.major.size':2,'ytick.major.size':2,'axes.spines.top':False,'axes.spines.right':False,
 'pdf.fonttype':42,'savefig.dpi':450,'savefig.bbox':'tight','savefig.pad_inches':0.02,'legend.frameon':False})
D='/data/iberenshtein/oil_figs/omri/output/Days above threshold/'
F={'Marine protected areas':'mpa','Desalination plants':'Dess','Ports':'Ports','Power plants':'PowerPlant'}
SITES=['E65','E54','G','Tamar','H','I']; SC={'E54':'#4A90D9','E65':'#F2A72B','G':'#E05A4F','H':'#1F6FA8','I':'#A8A8A8','Tamar':'#1E2F55'}
X={}
for lab,f in F.items():
    t=pd.read_csv(f'{D}{f}_summary_days_above_trsh_30000ton.csv',header=None,names=['site','oil','date','asset','a','b'])
    t=t[t.oil=='GENERIC MEDIUM CRUDE']
    t=t.assign(days=t.a/24)  # column a = hours above threshold
    X[lab]=t.groupby(['site','date']).days.sum().unstack().reindex(SITES).fillna(0)
dates=X['Ports'].columns; nD=len(dates); idx=rng.integers(0,nD,(NB,nD))
fig=plt.figure(figsize=(180*MM,72*MM)); axs=[fig.add_axes([0.07+i*0.138,0.18,0.11,0.66]) for i in range(4)]
rows=[]
for ax,(lab,M) in zip(axs,X.items()):
    V=M.values; bs=V[:,idx].mean(2)   # (site,NB) mean exposure days per scenario
    for i,s in enumerate(SITES):
        m=V[i].mean(); lo,hi=np.percentile(bs[i],[2.5,97.5]); y=len(SITES)-1-i
        ax.plot([lo,hi],[y,y],color=SC[s],lw=1.2,solid_capstyle='butt'); ax.plot(m,y,'o',ms=3.5,mfc=SC[s],mec='k',mew=0.4)
        rows.append((lab,s,round(m,2),round(lo,2),round(hi,2)))
    ax.set_yticks(range(len(SITES))); ax.set_yticklabels(SITES[::-1] if ax is axs[0] else []); ax.set_xlim(left=0)
    ax.set_title(lab,fontsize=6,fontweight='bold',loc='left'); ax.set_xlabel('Days per scenario')
axs[0].text(-0.55,1.12,'a',transform=axs[0].transAxes,fontsize=8,fontweight='bold')
pd.DataFrame(rows,columns=['asset','site','mean_days','ci_lo','ci_hi']).to_csv('FigS_rank_stability_CI_v3.csv',index=False)
# panel b: rank position distribution by mean exposure rank (6 = highest)
allr=[pd.DataFrame(M.values[:,idx].sum(2).T).rank(axis=1,method='min',ascending=True).values for M in X.values()]
meanr=np.mean(allr,axis=0); pos=pd.DataFrame(meanr).rank(axis=1,method='min').values
dist=np.array([[np.mean(pos[:,s]==p) for p in range(1,7)] for s in range(6)])
axB=fig.add_axes([0.66,0.18,0.24,0.66]); im=axB.imshow(dist,cmap='magma_r',vmin=0,vmax=1,aspect='auto')
for i in range(6):
    for p in range(6):
        v=dist[i,p]
        if v>=0.005: axB.text(p,i,f'{100*v:.0f}',ha='center',va='center',fontsize=5,color='w' if v>0.5 else 'k')
axB.set_yticks(range(6)); axB.set_yticklabels(SITES); axB.set_xticks(range(6)); axB.set_xticklabels(range(1,7)); axB.tick_params(length=0)
for sp in axB.spines.values(): sp.set_visible(False)
axB.set_xlabel('Rank by mean exposure (6 = highest impact)')
cb=fig.colorbar(im,ax=axB,fraction=0.06,pad=0.03); cb.outline.set_linewidth(0.4); cb.set_label('Share of resamples'); cb.set_ticks([0,.5,1]); cb.set_ticklabels(['0','50%','100%'])
axB.text(-0.25,1.12,'b',transform=axB.transAxes,fontsize=8,fontweight='bold')
fig.savefig('FigS_rank_stability_v3.pdf'); fig.savefig('FigS_rank_stability_v3.png',dpi=300)
print(pd.DataFrame(rows,columns=['asset','site','mean','lo','hi']).to_string())
