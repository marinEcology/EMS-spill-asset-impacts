clear all
warning('off', 'all');

listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.mat'));
[ShippingRoutes, SRData] = readgeoraster("C:\Users\olapidot\Oil_spills_extents\shapesAteret\ShippingRoutes\allactstatTIFF.tif") ; 
CellExtent=0.0079;
[Lon_q, Lat_q] = meshgrid(SRData.LongitudeLimits(1):CellExtent:SRData.LongitudeLimits(2)+CellExtent, SRData.LatitudeLimits(2)+CellExtent:-CellExtent:SRData.LatitudeLimits(1));
ShippingRoutes([1],[1 2 277])= 0 ; %zeros in the top corners
ShippingRoutes=double(ShippingRoutes);
ShippingRoutes=ShippingRoutes ./ max(max(ShippingRoutes)) ; 

latlim = [SRData.LatitudeLimits(1) SRData.LatitudeLimits(2)];
lonlim = [SRData.LongitudeLimits(1) SRData.LongitudeLimits(2)];
worldmap(latlim,lonlim)
h = pcolorm(Lat_q,Lon_q, ShippingRoutes);
shading interp; % Smooths colors
geoshow('ne_10m_land.shp','FaceColor',[0.8 0.8 0.8]); %%.shp file downloaded from https://www.naturalearthdata.com/


% Define threshold
threshold=1000 ; %ppb

%set varibale to sum
scenrio = string.empty;  
park = string.empty; 
risk = string.empty; 
max_conc = string.empty; 

%load con map
for i=1:size(listing,1)
matid=listing(i).name ; 
load(matid)
disp(datetime('now'))
disp(matid)

%find the particales inside the Dess polygon
lon = 31:0.01:36 ; 
lat = 31:0.01:36 ; 
d_lon = abs(lon(2) - lon(1));
d_lat = abs(lat(2) - lat(1));
%Pre-allocate your mask
any_intercept_mask = false(501, 501);
rlim= [find(lat==(floor(min(latlim)*100)/100)), find(lat==(ceil(max(latlim)*100)/100))];
clim= [find(lat==(floor(min(lonlim)*100)/100)), find(lat==(ceil(max(lonlim)*100)/100))];
%%Loop through cells 
for r = min(rlim):max(rlim) %1:501
    for c = min(clim):max(clim) %1:501
        % Create a square for the current grid cell
        cell_lon = [lon(c), lon(c)+d_lon, lon(c)+d_lon, lon(c)];
        cell_lat = [lat(r), lat(r), lat(r)+d_lat, lat(r)+d_lat];
        cell_poly = polyshape(cell_lat, cell_lon);
        % Check for ANY overlap
        if inpolygon(polylat,polylon, cell_lat,cell_lon)
            any_intercept_mask(r,c) = true;
        end
            
    end
end

%indices
[row_ind, col_ind] = find(any_intercept_mask);
%%linear indexing
sz = [size(Alldepth_conc_grided, 1), size(Alldepth_conc_grided, 2)];
ind = sub2ind(sz, row_ind, col_ind);

if isempty(ind)
    scenrio(end+1) = listing(i).name ; 
    site(end+1) = Dess(k).Name ; 
    hours(end+1) = 0 ;
    max_conc(end+1)=0 ; 
else
    scenrio(end+1) = listing(i).name ; 
    site(end+1) = Dess(k).Name ; 
    for s=1:size(Alldepth_conc_grided,3)
        slice = Alldepth_conc_grided(:,:,s);
        hourly_sum_conc(:, s) = slice(ind); % Extract 2D points from this specific slice
    end
    [rows_above_trsh, col_above_trsh]= find(hourly_sum_conc>threshold) ; 
    ind_above_trsh = find(hourly_sum_conc>threshold) ; 
        if isempty(ind_above_trsh)
            max_conc(end+1)=0 ;
            hours(end+1) = 0 ; 
        else
        max_conc(end+1)=max(hourly_sum_conc(ind_above_trsh));
        hours(end+1) = nnz(unique(col_above_trsh)) ; 
        end 

end
clear hourly_sum_conc
clear ind
clear ind_above_trsh
clear rows_above_trsh
clear col_above_trsh

end




conc_map= NaN(size(ShippingRoutes,1),size(ShippingRoutes,2)) ;

for l=1:size(ShippingRoutes,1) %Long
    for m=1:size(ShippingRoutes,2)  %Lat
    Lon_q(1,m)
    Lat_q(l,1)
    SR=ShippingRoutes(l,m);
    end
end





%find the particales inside the MPA polygon
[in] = inpolygon(latAxis_oil,lonAxis_oil,polylat, polylon) ; 
ind = find(in==1) ; 
if isempty(ind)
    scenrio(end+1) = listing(i).name ; 
    park(end+1) = MPA(k).PARK_ENG_N ; 
    hours(end+1) = 0 ;
    max_conc(end+1)=0 ;
    clear ind
else    %find the particales inside the MPA polygon 
    InpolyZ=z_oil(ind) ; %meter in minus value
    InpolyLon=lonAxis_oil(ind);
    InpolyLat=latAxis_oil(ind); 
    InpolyOilMass=oil_mass(ind); %Kg
    % convert to ppb
    for p=1:size(ind,1) 
    GridcellArea(p)=areaquad(double(InpolyLat(p)), double(InpolyLon(p)), double(InpolyLat(p)+0.01), double(InpolyLon(p)+0.01), wgs84);
    if InpolyZ(p)<=0 & InpolyZ(p)>-1
        delta_depth(p)=1 ; 
    elseif InpolyZ(p)<=-1 & InpolyZ(p)>-5 
        delta_depth(p)=4 ;
    elseif InpolyZ(p)<=-5 & InpolyZ(p)>-30 
        delta_depth(p)=25 ;
    elseif InpolyZ(p)<=-30 & InpolyZ(p)>-50 
        delta_depth(p)=20 ;
    elseif InpolyZ(p)<=-50 & InpolyZ(p)>-100 
        delta_depth(p)=50 ;
    elseif InpolyZ(p)<=-100 & InpolyZ(p)>-300 
        delta_depth(p)=200 ;
    elseif InpolyZ(p)<=-300 & InpolyZ(p)>-500 
        delta_depth(p)=200 ;
    end %end of delta depth
    %%Calculate oil concnetarions in ppb (1000000 *kg/m^3)
    InpolyOilConc(p) = InpolyOilMass(p) ./  (GridcellArea(p) * delta_depth(p)) ; %devid the mas in kg by area and meter depth
    InpolyOilConc(p) = 1000000 * InpolyOilConc(p) ; %% convert to ppb
    end %end of p conversion to conc

%%count day above threshold
ind = ind(find(InpolyOilConc>threshold)) ; 
A=size(oil_mass);
[row_index, col_index] = ind2sub(A, ind);  %finding the steps (rows)
scenrio(end+1) = listing(i).name ; 
park(end+1) = MPA(k).PARK_ENG_N ; 
hours(end+1) = nnz(unique(row_index)) ;
max_conc(end+1)=max(InpolyOilConc) ;    
end % end of partical calculation
clear ind
clear InpolyOilConc


T = table(scenrio(:), park(:), hours(:), max_conc(:),'VariableNames', {'scenrio', 'park', 'hours','max_conc'});
writetable(T, "mpa_summary_days_above_trsh.csv");