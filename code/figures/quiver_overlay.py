"""Overlay mean surface currents (CMEMS LowRes forcing, 12 scenario windows) on the all-site maximum-concentration map."""
import numpy as np, netCDF4 as nc, glob, os, subprocess, matplotlib as mpl; mpl.use('Agg')
import matplotlib.pyplot as plt, cartopy.crs as ccrs, cartopy.feature as cf
from scipy.ndimage import gaussian_filter
MM=1/25.4; W='/data/iberenshtein/oil_figs/si_season'; os.chdir(W); os.makedirs('cur',exist_ok=True)
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':6,'pdf.fonttype':42,'savefig.dpi':300,'savefig.bbox':'tight'})
SEAS={'Summer':['20170701','20180615','20190701','20200625'],'Winter':['20170106','20171201','20190106','20200106'],'Storm':['20170124','20190111','20190202','20200314']}
acc={}
for se,dts in SEAS.items():
    for dt in dts:
        out=f'cur/mean_{dt}.npz'
        if not os.path.exists(out):
            f=f'cur/c_{dt}.nc'; subprocess.run(['/home/iberenshtein/bin/rclone','copyto',f'nas:Igal/Assaf_Igal_currents_storage/LowRes/currents{dt}_42_days.nc',f],check=True)
            d=nc.Dataset(f); v={k:d[k] for k in d.variables}
            U=d['u']; V=d['v']; dims=U.dimensions; print(dt,dims,U.shape)
            # surface: depth index 0 along the depth dim
            sl=[slice(None)]*U.ndim
            for i,dn in enumerate(dims):
                if 'depth' in dn.lower() or dn.lower() in ('z','lev','level','s_rho'): sl[i]=0
            u=np.ma.filled(U[tuple(sl)].astype(float),np.nan); vv=np.ma.filled(V[tuple(sl)].astype(float),np.nan)
            u[np.abs(u)>10]=np.nan; vv[np.abs(vv)>10]=np.nan
            np.savez(out,u=np.nanmean(u,0),v=np.nanmean(vv,0),lon=d['lon'][:],lat=d['lat'][:]); d.close(); os.remove(f)
        z=np.load(out); acc.setdefault(se,[]).append((z['u'],z['v'])); LON,LAT=z['lon'],z['lat']
mean={se:(np.nanmean([a[0] for a in L],0),np.nanmean([a[1] for a in L],0)) for se,L in acc.items()}
mean['All']=(np.nanmean([mean[s][0] for s in SEAS],0),np.nanmean([mean[s][1] for s in SEAS],0))
z=np.load('cmax30000.npz'); C=z['cmax'].max(0); lat=np.unique(z['lat']); lon=np.unique(z['lon'])
if C.shape[0]!=len(lat): C=C.T
SITES={'E65':(34.063029,31.923470),'E54':(33.8529,32.2637),'G':(33.346193,32.717234),'H':(33.419625,33.066910),'I':(33.860217,33.353644),'Tamar':(34.010577,33.000471)}
land=cf.NaturalEarthFeature('physical','land','10m',facecolor='#e0e0e0',edgecolor='#8c8c8c',linewidth=0.3)
def panel(ax,u,v,title,step=5,scale=2.0):
    ax.set_extent([32,36,31,35],ccrs.PlateCarree())
    ax.pcolormesh(lon,lat,np.ma.masked_where(C<=0,np.log10(C+1)),cmap='magma_r',vmin=0,vmax=5,transform=ccrs.PlateCarree(),shading='auto',rasterized=True)
    ax.contour(lon,lat,gaussian_filter((C>500).astype(float),1.5),levels=[0.5],colors='k',linewidths=0.5,transform=ccrs.PlateCarree())
    ax.add_feature(land,zorder=3)
    X,Y=np.meshgrid(LON,LAT); s=(slice(None,None,step),slice(None,None,step))
    q=ax.quiver(X[s],Y[s],u[s],v[s],color='w',edgecolor='k',linewidth=0.15,scale=scale,scale_units='inches',width=0.0025,headwidth=4,transform=ccrs.PlateCarree(),zorder=4)
    ax.quiverkey(q,0.12,0.06,0.2,'0.2 m s$^{-1}$',labelpos='E',coordinates='axes',fontproperties={'size':5.5},color='k')
    for n,(x,y) in SITES.items(): ax.plot(x,y,'+',color='w',ms=5,mew=1.2,transform=ccrs.PlateCarree(),zorder=5); ax.text(x+0.05,y+0.05,n,fontsize=5.5,color='k',transform=ccrs.PlateCarree(),zorder=5,bbox=dict(fc='w',ec='none',pad=0.5,alpha=0.8))
    gl=ax.gridlines(draw_labels=True,lw=0,xlocs=[32,33,34,35,36],ylocs=[31,32,33,34,35]); gl.top_labels=gl.right_labels=False
    ax.set_title(title,fontsize=7,loc='left')
print('LON res',np.diff(LON)[:2], 'mean speed all', np.nanmean(np.hypot(*mean['All'])))
st=max(1,int(round(0.2/abs(float(np.diff(LON)[0])))))
fig=plt.figure(figsize=(110*MM,110*MM)); ax=fig.add_subplot(projection=ccrs.PlateCarree()); panel(ax,*mean['All'],'Mean surface current, all 12 scenario periods',step=st)
fig.savefig('Fig4a_quiver_preview.png'); plt.close(fig)
fig,axs=plt.subplots(1,3,figsize=(180*MM,68*MM),subplot_kw={'projection':ccrs.PlateCarree()})
for ax,se in zip(axs,SEAS): panel(ax,*mean[se],f'{se} mean surface current',step=st)
fig.savefig('Fig4a_quiver_seasonal_preview.png'); plt.close(fig); print('DONE')
