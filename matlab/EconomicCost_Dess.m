
clear all
warning('off', 'all');

%% Input files
listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.mat'));

Dess = shaperead("C:\Users\olapidot\Oil_spills_extents\shapesAteret\DesalinationPlants\DesalinationPlants.shp");

Dess(1).Name = "Maagan Michael";
[Dess(2:4).Name] = deal("Hadera");
[Dess(5:7).Name] = deal("Sorek1");
[Dess(8:10).Name] = deal("Palmahim");
[Dess(11:13).Name] = deal("Ashdod");
[Dess(14:16).Name] = deal("Ashkelon");
[Dess(17:19).Name] = deal("Sorek2");
[Dess(20:21).Name] = deal("Western Galilee"); 

%% Parameters
proj = projcrs(2039);

lower_threshold = 300;
upper_threshold = 500;

disruption_method = "log-linear"; % "linear", "log-linear", "binary"

lon = 31:0.01:36;
lat = 31:0.01:36;

d_lon = abs(lon(2) - lon(1));
d_lat = abs(lat(2) - lat(1));

%% Load economic costs
EconomicKeys = readtable("EconomicKeys.xlsx");

economic_names = string(EconomicKeys.("AssetName"));
daily_costs = EconomicKeys.("LossPerDay_USDMillion_");

%% Output variables
scenario = strings(0,1);
site = strings(0,1);
hours = [];
max_conc = [];
potential_loss = [];

%% Main loop
for i = 1:length(listing)

    matid = listing(i).name;

    load(fullfile(listing(i).folder, matid), 'Alldepth_conc_grided');

    disp(datetime('now'));
    disp(matid);

    for k = [1,2,5,8,12,15,17,20]

        disp(Dess(k).Name);

        %% Convert intake coordinates to lon/lat
        [polylat, polylon] = projinv(proj, Dess(k).X, Dess(k).Y);

        %% Original spatial grid identification using inpolygon

        any_intercept_mask = false(501,501);

        rlim = [find(lat == floor(polylat*100)/100), ...
                find(lat == ceil(polylat*100)/100)];

        clim = [find(lon == floor(polylon*100)/100), ...
                find(lon == ceil(polylon*100)/100)];

        for r = min(rlim):max(rlim)

            for c = min(clim):max(clim)

                cell_lon = [lon(c), lon(c)+d_lon, ...
                            lon(c)+d_lon, lon(c)];

                cell_lat = [lat(r), lat(r), ...
                            lat(r)+d_lat, lat(r)+d_lat];

                if inpolygon(polylat,polylon,cell_lat,cell_lon)

                    any_intercept_mask(r,c) = true;

                end

            end

        end

        %% Linear indexing
        [row_ind,col_ind] = find(any_intercept_mask);

        sz = [size(Alldepth_conc_grided,1), ...
              size(Alldepth_conc_grided,2)];

        ind = sub2ind(sz,row_ind,col_ind);

        %% Extract hourly concentrations using original method

        if isempty(ind)

            hourly_sum_conc = zeros(0,size(Alldepth_conc_grided,3));

        else

            hourly_sum_conc = zeros(length(ind), ...
                                     size(Alldepth_conc_grided,3));

            for s = 1:size(Alldepth_conc_grided,3)

                slice = Alldepth_conc_grided(:,:,s);

                hourly_sum_conc(:,s) = slice(ind);

            end

        end

        %% Exposure calculation

        ind_above_threshold = find(hourly_sum_conc > lower_threshold);

        if isempty(ind_above_threshold)

            exposure_hours = 0;
            maximum_concentration = 0;

        else

            [~,col_above_threshold] = find(hourly_sum_conc > lower_threshold);

            exposure_hours = nnz(unique(col_above_threshold));

            maximum_concentration = max(hourly_sum_conc(ind_above_threshold));

        end

        %% Economic loss calculation

        cost_idx = find(economic_names == string(Dess(k).Name),1);

        if isempty(cost_idx) || isnan(daily_costs(cost_idx))

            total_loss = NaN;

        else

            hourly_cost = daily_costs(cost_idx)/24;

            % Calculate hourly maximum concentration across intake cells
            if isempty(hourly_sum_conc)

                C = zeros(size(Alldepth_conc_grided,3),1);

            else

                C = max(hourly_sum_conc,[],1)';
                
            end

            % Calculate hourly disruption fraction
            f = zeros(size(C));

            if disruption_method == "linear"

                f(C >= upper_threshold) = 1;

                between = C > lower_threshold & C < upper_threshold;

                f(between) = ...
                    (C(between)-lower_threshold) ./ ...
                    (upper_threshold-lower_threshold);

            elseif disruption_method == "log-linear"

                f(C >= upper_threshold) = 1;

                between = C > lower_threshold & C < upper_threshold;

                f(between) = ...
                    (log10(C(between))-log10(lower_threshold)) ./ ...
                    (log10(upper_threshold)-log10(lower_threshold));

            elseif disruption_method == "binary"

                f(C > lower_threshold) = 1;

            else

                error('Unknown disruption method: %s',disruption_method);

            end

            % Total potential economic loss
            total_loss = sum(hourly_cost .* f);

        end

        %% Store results

        scenario(end+1,1) = string(matid);
        site(end+1,1) = string(Dess(k).Name);
        hours(end+1,1) = exposure_hours;
        max_conc(end+1,1) = maximum_concentration;
        potential_loss(end+1,1) = total_loss;

        %% Display results

        fprintf('Intersecting cells: %d\n',length(ind));
        fprintf('Exposure hours: %d\n',exposure_hours);
        fprintf('Maximum concentration: %.2f ppb\n',maximum_concentration);
        fprintf('Potential loss: %.4f million USD\n',total_loss);

    end

    clear Alldepth_conc_grided

end

%% Save results

T = table(scenario,site,hours,max_conc,potential_loss, ...
    'VariableNames', ...
    {'scenario','site','hours','max_conc','potential_loss'});

output_filename = "Dess_economic_summary_" + disruption_method + ".csv";

writetable(T,output_filename);
