"""SI: seasonal maximum-concentration maps per release site (30,000 t), Nature style."""
from scipy.ndimage import gaussian_filter
import numpy as np, pandas as pd, os, matplotlib as mpl; mpl.use('Agg')
import matplotlib.pyplot as plt, cartopy.crs as ccrs, cartopy.feature as cf
MM=1/25.4; OUT='si_season_out'; os.makedirs(OUT,exist_ok=True)
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':6,
 'axes.linewidth':0.5,'pdf.fonttype':42,'savefig.dpi':450,'savefig.bbox':'tight','savefig.pad_inches':0.02})
z=np.load('cmax30000.npz',allow_pickle=True)
C=z['cmax']; site=z['site']; oil=z['oil']; date=z['date']
lon=np.unique(z['lon']); lat=np.unique(z['lat'])
SITES={'E65':(34.063029,31.923470),'E54':(33.8529,32.2637),'G':(33.346193,32.717234),'H':(33.419625,33.066910),'I':(33.860217,33.353644),'Tamar':(34.010577,33.000471)}
SEAS={'Summer':['20170701','20180615','20190701','20200625'],'Winter':['20170106','20171201','20190106','20200106'],'Storm':['20170124','20190111','20190202','20200314']}
OILS={'GENERIC MEDIUM CRUDE':'crude','SABLE ISLAND CONDENSATE':'condensate'}
land=cf.NaturalEarthFeature('physical','land','10m',facecolor='#d9d9d9',edgecolor='#8c8c8c',linewidth=0.3)
# grid cell area (km2)
R=6371.0088; dl=0.01; A=(R**2*np.deg2rad(dl)*np.abs(np.sin(np.deg2rad(lat+dl/2))-np.sin(np.deg2rad(lat-dl/2))))[:,None]*np.ones((1,len(lon)))
def grid(k):
    M=C[k]; return M if M.shape==(len(lat),len(lon)) else M.T
rows=[]
for k in range(len(site)):
    M=grid(k); se=[s for s,d in SEAS.items() if date[k] in d]; se=se[0] if se else '?'
    rows.append(dict(site=site[k],oil=OILS.get(oil[k],oil[k]),date=date[k],season=se,cmax=float(M.max()),
        area66=float(A[M>66].sum()),area500=float(A[M>500].sum()),area1000=float(A[M>1000].sum()),
        lat_max_500=float(lat[np.where((M>500).any(1))[0]].max()) if (M>500).any() else np.nan))
T=pd.DataFrame(rows); T.to_csv(f'{OUT}/SI_extent_by_scenario.csv',index=False)
S=T.groupby(['oil','season'])[['area66','area500','lat_max_500']].agg(['median','min','max']).round(0); S.to_csv(f'{OUT}/SI_extent_summary_by_season.csv'); print(S)
print(T.groupby(['oil','site'])['area500'].median().round(0).unstack())
norm=mpl.colors.Normalize(0,5); cmap=plt.get_cmap('magma_r')
for o,olab in OILS.items():
    for s,(x0,y0) in SITES.items():
        fig,axs=plt.subplots(3,4,figsize=(180*MM,150*MM),subplot_kw={'projection':ccrs.PlateCarree()},gridspec_kw={'wspace':0.04,'hspace':0.08})
        for r,(se,dts) in enumerate(SEAS.items()):
            for c,dt in enumerate(dts):
                ax=axs[r,c]; ax.set_extent([31,36,31,36],ccrs.PlateCarree())
                k=np.where((site==s)&(oil==o)&(date==dt))[0]
                if len(k):
                    M=grid(k[0]); V=np.log10(M+1); V=np.ma.masked_where(M<=0,V)
                    pm=ax.pcolormesh(lon,lat,V,cmap=cmap,norm=norm,transform=ccrs.PlateCarree(),shading='auto',rasterized=True)
                    ax.contour(lon,lat,gaussian_filter((M>500).astype(float),1.5),levels=[0.5],colors='#0072B2',linewidths=0.6,transform=ccrs.PlateCarree(),zorder=2)
                ax.add_feature(land,zorder=3); ax.plot(x0,y0,marker='+',color='k',ms=4,mew=0.8,transform=ccrs.PlateCarree(),zorder=4)
                ax.text(0.03,0.95,f'{dt[6:8]}/{dt[4:6]}/{dt[:4]}',transform=ax.transAxes,fontsize=5.5,va='top',zorder=5)
                gl=ax.gridlines(draw_labels=True,lw=0,xlocs=[32,34,36],ylocs=[32,34,36]); gl.top_labels=gl.right_labels=False
                gl.left_labels=(c==0); gl.bottom_labels=(r==2); gl.xlabel_style=gl.ylabel_style={'size':5.5}
                if c==0: ax.text(-0.3,0.5,se,transform=ax.transAxes,rotation=90,va='center',ha='center',fontsize=7)
        for ax,l in zip(axs[:,0],'abc'): ax.text(-0.42,1.0,l,transform=ax.transAxes,fontsize=8,fontweight='bold',va='top')
        cb=fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=cmap),ax=axs,shrink=0.5,pad=0.015,aspect=25)
        cb.set_label('Maximum concentration, log$_{10}$(C$_{max}$ + 1) (ppb)'); cb.outline.set_linewidth(0.4)
        fig.savefig(f'{OUT}/SI_seasonal_extent_{s}_{olab}.pdf'); fig.savefig(f'{OUT}/SI_seasonal_extent_{s}_{olab}.png',dpi=200); plt.close(fig)
print('DONE')
