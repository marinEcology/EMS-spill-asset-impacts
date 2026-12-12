clear all
warning('off', 'all');

listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\SELIPS_Scenrio of 30000 tonns",'*.mat'));
MPA = shaperead("C:\Users\olapidot\Oil_spills_extents\shapesAteret\MPAs\MPAs in teritorrial waters Jan 2024.shp") ; 
% Define projection
proj = projcrs(32636);   % WGS84 / UTM zone 36N for MPA
% Define threshold
threshold=66 ; %66 ppb  of crude oil equals to ~1ppb of PAHs
%set varibale to sum
scenrio = string.empty;  
park = string.empty; 
hours = string.empty; 
max_conc = string.empty;  

%load con map
for i=1:size(listing,1)
matid=listing(i).name ; 
load(matid)
disp(datetime('now'))
disp(matid)

for k=1:size(MPA,1)  
    if (MPA(k).STATUS_COD==1) %only for decleared mpa
% Convert to lat/lon
disp(MPA(k).PARK_ENG_N)
polylat = [] ; 
polylon = [] ;
[polylat, polylon] = projinv(proj, MPA(k).X, MPA(k).Y) ;
geoshow(polylat, polylon);

%find the particales inside the MPA polygon
lon = 31:0.01:36 ; 
lat = 31:0.01:36 ; 
d_lon = abs(lon(2) - lon(1));
d_lat = abs(lat(2) - lat(1));
%convert the polygon to grid cell
pgon = polyshape(polylat,polylon);
%Pre-allocate your mask
any_intercept_mask = false(501, 501);
rlim= [find(lat==(floor(min(polylat)*100)/100)), find(lat==(ceil(max(polylat)*100)/100))];
clim= [find(lon==(floor(min(polylon)*100)/100)), find(lon==(ceil(max(polylon)*100)/100))];
%%Loop through cells 
for r = min(rlim):max(rlim) %1:501
    for c = min(clim):max(clim) %1:501
        % Create a square for the current grid cell
        cell_lon = [lon(c), lon(c)+d_lon, lon(c)+d_lon, lon(c)];
        cell_lat = [lat(r), lat(r), lat(r)+d_lat, lat(r)+d_lat];
        cell_poly = polyshape(cell_lat, cell_lon);
        % Check for ANY overlap
        overlap_poly = intersect(pgon, cell_poly);
        if area(overlap_poly) > 0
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
    park(end+1) = MPA(k).PARK_ENG_N ; 
    hours(end+1) = 0 ;
    max_conc(end+1)=0 ; 
else
    scenrio(end+1) = listing(i).name ; 
    park(end+1) = MPA(k).PARK_ENG_N ; 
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

    else  %MPA(k).STATUS_COD !=1
        continue
end %end of MPA(k).STATUS_COD
end %end of MPAs
end

T = table(scenrio(:), park(:), hours(:), max_conc(:),'VariableNames', {'scenrio', 'park', 'hours','max_conc'});
%writetable(T, "TRY_mpa_summary_days_above_trsh.csv");