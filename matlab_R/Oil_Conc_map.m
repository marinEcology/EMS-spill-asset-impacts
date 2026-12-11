
% This function creates map of oil concentations for specific file
% The input is an netcdf file name.
% The function finds the %MAXIMAL concentraion along all 14 depth layers.
% The output is saved .m file of one map concentaions in ppb for
% all the 42 days time series (985 steps). grided in resoultuion of 0.01 x 0.01
% (501 x 501 cells). 
% The map is constrcuted of 501 x 501 x 985 cells and latAxis_oil
% lonAxis_oil variables that include the lat lon value of the map

function [Alldepth_conc_grided] = Oil_Conc_map(nest_filename)
%disp(datetime('now'))
disp(nest_filename)
%% read in the nest data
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
% Get the values of diameter from the nestfile
variddiameter = netcdf.inqVarID(ncid,'diameter');
diameter_oil = netcdf.getVar(ncid,variddiameter);
% Get the values of density from the nestfile
variddensity = netcdf.inqVarID(ncid,'density');
density_oil = netcdf.getVar(ncid,variddensity);
% Get the values of time from the nestfile
varidtime = netcdf.inqVarID(ncid,'time');
time_oil = netcdf.getVar(ncid,varidtime);
% Get the values of depth from the nestfile
varidz = netcdf.inqVarID(ncid,'z');
z_oil = netcdf.getVar(ncid,varidz);

modeled_oil_mass= oil_mass ; 

%%split the data into 14 vertical leyers
for j= 1:1:14  %14 vertical leyers
depth = [0,1,5,30,50,100,300,500,700,1000,1300,1600,2000,2500,3000];
startdepth= depth(j) ; 
enddepth = depth(j+1) ; 
delta_depth = abs(enddepth-startdepth) ; 
[ind]=find(z_oil<=-(startdepth) & z_oil>(-enddepth));  
oil_mass = zeros([size(modeled_oil_mass,1) size(modeled_oil_mass,2)]);
oil_mass(ind)=modeled_oil_mass(ind);
 %%preparing oil conc tabels
%%%0.01°E x 0.01°N 
[Lon_q, Lat_q] = meshgrid(31:0.01:36, 31:0.01:36);
Lon_q = Lon_q(:);
Lat_q = Lat_q(:);
conc_map = zeros([size(Lat_q,1) size(oil_mass,1) ]);
oil_GridcellArea = zeros([size(Lat_q,1) size(oil_mass,1)]);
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

%%calulate Grid cell area
for g=1:size(Lat_q,1)
    lon=Lon_q(g);
    lat=Lat_q(g);
    oil_GridcellArea(g,1:T)=areaquad(lat, lon, lat+0.01, lon+0.01, wgs84); 
end 

%%Calculate oil concnetarions in ppb (1000000 *kg/m^3)
conc_map = conc_map ./ (oil_GridcellArea * delta_depth) ; %devide the oil mass in kg by area and meter depth
conc_map = 1000000 * conc_map ; %% convert to ppb
Alldepth_conc_grided(:,:,j)=conc_map; 

end %end of j vertical leyers

disp(datetime('now'))
disp('All vertical leyers have calculated')
%%find the maximum conentraion along all depths 
Alldepth_conc_grided=max(Alldepth_conc_grided,[],3);
Alldepth_conc_grided=reshape(Alldepth_conc_grided,501,501,size(oil_mass,1));
file_name = ['Alldepth_conc_', extractBefore(nest_filename, strlength(nest_filename)-8), '.mat'];
save(file_name, 'Alldepth_conc_grided','Lon_q','Lat_q');
disp(datetime('now'))
disp('mat file saved')
end
