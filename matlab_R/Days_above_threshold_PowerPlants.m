clear all
warning('off', 'all');

listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.mat'));
PP = shaperead("C:\Users\olapidot\Oil_spills_extents\shapesAteret\PowerPlants\PowerPlant.shp");
PP(1).Id="Haifa's Power plant";
PP(2).Id="Hadera's Power plant" ; 
PP(3).Id="Tel Aviv's Power plant" ; 
PP(4).Id="Ashdod's Power plant" ; 
PP(5).Id="Ashdod's Power plant" ; 
PP(6).Id="Ashkelon's Power plant" ; 



% Define projection
proj = projcrs(32636);   % WGS84 / UTM zone 36N for PP
% Define threshold
threshold=1000 ; %ppb
%set varibale to sum
scenrio = string.empty;  
station = string.empty; 
hours = string.empty; 
max_conc = string.empty;  

%load con map
for i=1:size(listing,1)
matid=listing(i).name ; 
load(matid)
disp(datetime('now'))
disp(matid)

for k=[ 1,2,3,4,6]  %skipping the second Ashdod power plant
% Convert to lat/lon
disp(PP(k).Id)
polylat = [] ; 
polylon = [] ;
[polylat, polylon] = projinv(proj, PP(k).X, PP(k).Y) ;
geoshow(polylat, polylon);

%find the particales inside the PP polygon
lon = 31:0.01:36 ; 
lat = 31:0.01:36 ; 
d_lon = abs(lon(2) - lon(1));
d_lat = abs(lat(2) - lat(1));
%convert the polygon to grid cell
pgon = polyshape(polylat,polylon);
%Pre-allocate your mask
any_intercept_mask = false(501, 501);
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
    station(end+1) = PP(k).Id ; 
    hours(end+1) = 0 ;
    max_conc(end+1)=0 ; 
else
    scenrio(end+1) = listing(i).name ; 
    station(end+1) = PP(k).Id ; 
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
end %end of PP

end

T = table(scenrio(:), station(:), hours(:), max_conc(:),'VariableNames', {'scenrio', 'park', 'hours','max_conc'});
writetable(T, "PowerPlant_summary_days_above_trsh.csv");