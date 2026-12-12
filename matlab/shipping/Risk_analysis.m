clear all
warning('off', 'all');

listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.nc'));
[ShippingRoutes, SRData] = readgeoraster("C:\Users\olapidot\Oil_spills_extents\shapesAteret\ShippingRoutes\allactstatTIFF.tif") ; 
CellExtent=0.0079;
[Lon_q, Lat_q] = meshgrid(SRData.LongitudeLimits(1):CellExtent:SRData.LongitudeLimits(2)+CellExtent, SRData.LatitudeLimits(2)+CellExtent:-CellExtent:SRData.LatitudeLimits(1));
ShippingRoutes([1],[1 2 277])= 0 ; %zeros in the top corners
ShippingRoutes=double(ShippingRoutes);
ShippingRoutes=ShippingRoutes ./ max(max(ShippingRoutes)) ; 

figure;
subplot(1,3,1)
%latlim = [SRData.LatitudeLimits(1) SRData.LatitudeLimits(2)];
%lonlim = [SRData.LongitudeLimits(1) SRData.LongitudeLimits(2)];
latlim = [31.6 33.5] ; 
lonlim = [33 35.5] ;
worldmap(latlim,lonlim)
h = pcolorm(Lat_q,Lon_q, ShippingRoutes);
shading interp; % Smooths colors
geoshow('ne_10m_land.shp','FaceColor',[0.8 0.8 0.8]); %%.shp file downloaded from https://www.naturalearthdata.com/
plotm(31.83, 34.64, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.83, 34.64, ' Ashdod', 'FontSize', 12)
plotm(32.794, 34.989, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.794, 34.989, ' Haifa', 'FontSize', 12)
plotm(32.47, 34.88, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.47, 34.88, ' Hadera', 'FontSize', 12)
plotm(31.6749, 34.575, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.6749, 34.575, ' Ashkelon', 'FontSize', 12)

for i=1:1:144
disp(i)
disp(datetime('now'))
nest_filename = listing(i).name ;
disp(nest_filename)
% open nestfile
ncid = netcdf.open(nest_filename,'NC_NOWRITE');
% Get the values of Longitude from the nestfile
varidLon = netcdf.inqVarID(ncid,'lon');
lonAxis_oil = netcdf.getVar(ncid,varidLon);
% Get the values of Latitude from the nestfile
varidLat = netcdf.inqVarID(ncid,'lat');
latAxis_oil = netcdf.getVar(ncid,varidLat);
% Get the values of oil mass in kg from the nestfile
mass_oil = netcdf.inqVarID(ncid,'mass_oil');
oil_mass = netcdf.getVar(ncid,mass_oil);
% Get the values of density from the nestfile
variddensity = netcdf.inqVarID(ncid,'density');
density_oil = netcdf.getVar(ncid,variddensity);
% Get the values of depth from the nestfile
varidz = netcdf.inqVarID(ncid,'z');
z_oil = netcdf.getVar(ncid,varidz);
modeled_oil_mass= oil_mass ; 

%creating a conc map of the surface layer  (between 0 to -1)
oil_mass = zeros([size(oil_mass,1) size(oil_mass,2)]); 
[ind]=find(z_oil>-1);  
oil_mass(ind)=modeled_oil_mass(ind);
oil_mass(find(oil_mass>0))=1 ; %change from mass to number of particales
[Lon_q, Lat_q] = meshgrid(31:0.01:36, 31:0.01:36);
Lon_q = Lon_q(:);
Lat_q = Lat_q(:);
conc_map = zeros([size(Lat_q,1) size(oil_mass,1) ]);
wgs84 = wgs84Ellipsoid("m");

for T=1:size(oil_mass,1) %% step from  1 to 985
 for p=1:size(oil_mass,2) %%p is partical number , out of 3000
     lonAxis=double(lonAxis_oil(T,p));
     latAxis=double(latAxis_oil(T,p));
     oil_mass_trial=oil_mass(T,p);     
     %oil_GridcellArea(gridcell_ind,T)=areaquad(round(latAxis,2),round(lonAxis,2),round(latAxis,2)+0.01,round(lonAxis,2)+0.01,wgs84); 
     if (oil_mass_trial~=0)
     gridcell_ind=find(Lon_q==round(lonAxis,2) & Lat_q==round(latAxis,2));
        if  (conc_map(gridcell_ind,T))~=0 %if the cell contain another value at this step (T) add the new value%
            %disp('the cell is not empty - add new value')
            conc_map(gridcell_ind,T)=conc_map(gridcell_ind,T) + oil_mass_trial;
        elseif (conc_map(gridcell_ind,T))==0 %else - the cell is empty - insert the new value
        %disp('the cell is empty - insert new value')
        conc_map(gridcell_ind,T)=oil_mass_trial;
        end
     elseif (oil_mass_trial ==0)
         %disp('continue')
         continue
     end   
 end %end of p particales

end %end of T steps

surface_particales=reshape(conc_map, 501,501,985);
surface_particales=max(surface_particales,[],3);
surface_particales=surface_particales/3000 ;%devided by 3000 particales
%surface_particales=surface_particales/max(max(surface_particales)); %normalize by the maximal value

All_Maps_surface_particales(:,:,i)=surface_particales; 
end

All_Maps_surface_particales=max(All_Maps_surface_particales,[],3);
writetable(All_Maps_surface_particales, 'All_Maps_surface_particales30000tonns.csv');
save('All_Maps_surface_particales30000tonns.mat', 'All_Maps_surface_particales');

subplot(1,3,2)
latlim = [31.6 33.5] ; 
lonlim = [33 35.5] ;
worldmap(latlim,lonlim)
h = pcolorm([31:0.01:36],[31:0.01:36], (All_Maps_surface_particales));
shading interp; % Smooths colors
geoshow('ne_10m_land.shp','FaceColor',[0.8 0.8 0.8]); %%.shp file downloaded from https://www.naturalearthdata.com/
textm(32.2637, 33.8529, '  E54','FontSize', 12)
plotm(32.2637, 33.8529, '+', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.923470, 34.063029, '  E65', 'FontSize', 12)
plotm(31.923470, 34.063029, '+', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.717234, 33.346193, '  G', 'FontSize', 12)
plotm(32.717234, 33.346193, '+', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(33.066910, 33.419625, '  H', 'FontSize', 12)
plotm(33.066910, 33.419625, '+', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(33.353644,33.860217, '  I', 'FontSize', 12)
plotm(33.353644,33.860217, '+', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(33.000471, 34.010577, '  Tamar', 'FontSize', 12)
plotm(33.000471, 34.010577, '+', 'MarkerSize',12,'MarkerEdgeColor', 'k')
plotm(31.83, 34.64, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.83, 34.64, ' Ashdod', 'FontSize', 12)
plotm(32.794, 34.989, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.794, 34.989, ' Haifa', 'FontSize', 12)
plotm(32.47, 34.88, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.47, 34.88, ' Hadera', 'FontSize', 12)
plotm(31.6749, 34.575, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.6749, 34.575, ' Ashkelon', 'FontSize', 12)


%interpolate the particales map (501 by 501) onto  pixels (252 by 277)  
[Lon_int, Lat_int] = meshgrid(SRData.LongitudeLimits(1):CellExtent:SRData.LongitudeLimits(2)+CellExtent, SRData.LatitudeLimits(2)+CellExtent:-CellExtent:SRData.LatitudeLimits(1));

All_Maps_surface_particales_interp = interp2([31:0.01:36], [31:0.01:36], ...
    All_Maps_surface_particales,Lon_int, Lat_int, 'linear', 0);   % outside area = 0


Risk_result = All_Maps_surface_particales_interp .* ShippingRoutes;
[Lon_q, Lat_q] = meshgrid(SRData.LongitudeLimits(1):CellExtent:SRData.LongitudeLimits(2)+CellExtent, SRData.LatitudeLimits(2)+CellExtent:-CellExtent:SRData.LatitudeLimits(1));

subplot(1,3,3)
latlim = [31.6 33.5] ; 
lonlim = [33 35.5] ;
worldmap(latlim,lonlim)
h = pcolorm(Lat_q,Lon_q, Risk_result);
colormap(jet)
geoshow('ne_10m_land.shp','FaceColor',[0.8 0.8 0.8]); %%.shp file downloaded from https://www.naturalearthdata.com/
plotm(31.83, 34.64, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.83, 34.64, ' Ashdod', 'FontSize', 12)
plotm(32.794, 34.989, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.794, 34.989, ' Haifa', 'FontSize', 12)
plotm(32.47, 34.88, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(32.47, 34.88, ' Hadera', 'FontSize', 12)
plotm(31.6749, 34.575, '.', 'MarkerSize',12,'MarkerEdgeColor', 'k')
textm(31.6749, 34.575, ' Ashkelon', 'FontSize', 12)


listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.mat'));
mass_q = NaN(501,501)';
for i=2:size(listing,1)
    matid=listing(i).name ; 
    load(matid)
    disp(datetime('now'))
    disp(matid)
    temp = Alldepth_conc_grided ; 
    temp = max(temp,[],3) ; 
    %temp = log10(temp+1) ; 
    mass_q(:,:,i) = temp ; 
end
mass_q=max(mass_q,[],3);    
ind = find(mass_q<1000);
mass_q(ind)=0;
ind = find(mass_q>1000);
mass_q(ind)=1;


subplot(2,2,4)
latlim = [31.6 33.5] ; 
lonlim = [33 35.5] ;
worldmap(latlim,lonlim)
h = pcolorm([31:0.01:36],[31:0.01:36], mass_q);
