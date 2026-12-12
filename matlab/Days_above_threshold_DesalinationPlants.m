clear all
warning('off', 'all');

listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.mat'));
Dess = shaperead("C:\Users\olapidot\Oil_spills_extents\shapesAteret\DesalinationPlants\DesalinationPlants.shp");
Dess(1).Name = "Maagan Michael" ; 
[Dess(2:4).Name] = deal("Hadera") ; 
[Dess(5:7).Name] = deal("Sorek1") ; 
[Dess(8:10).Name] = deal("Palmahim") ; 
[Dess(11:13).Name] = deal("Ashdod") ; 
[Dess(14:16).Name] = deal("Ashkelon") ; 
[Dess(17:19).Name] = deal("Sorek2") ; 
[Dess(20:21).Name] = deal("Western Galilee") ; 

% Define projection
proj = projcrs(2039);   %The Israel Transverse Mercator (ITM) projection (EPSG:2039) for Desalination Plants
% Define threshold
threshold=300 ; %ppb
%set varibale to sum
scenrio = string.empty;  
site = string.empty; 
hours = string.empty; 
max_conc = string.empty;  

%load con map
for i=1:size(listing,1)
matid=listing(i).name ; 
load(matid)
disp(datetime('now'))
disp(matid)

for k=[1,2,5,8,12,15,17,20]%1:size(Dess,1)  
% Convert to lat/lon
disp(Dess(k).Name)
polylat = [] ; 
polylon = [] ;
[polylat, polylon] = projinv(proj, Dess(k).X, Dess(k).Y) ;
geoshow(polylat, polylon);

%find the particales inside the Dess polygon
lon = 31:0.01:36 ; 
lat = 31:0.01:36 ; 
d_lon = abs(lon(2) - lon(1));
d_lat = abs(lat(2) - lat(1));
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
        if inpolygon(polylat,polylon, cell_lat,cell_lon)
            any_intercept_mask(r,c) = true;
        end
            
    end
end

%indices
[row_ind, col_ind] = find(any_intercept_mask);

fprintf('Number of intersecting cells: %d\n', length(row_ind));
disp([row_ind, col_ind]);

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
end %end of Dess

end

T = table(scenrio(:), site(:), hours(:), max_conc(:),'VariableNames', {'scenrio', 'site', 'hours','max_conc'});
writetable(T, "Dess_summary_days_above_trsh.csv");