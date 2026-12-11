
clear all
warning('off', 'all');

listing = dir(fullfile("C:\Users\olapidot\Oil_spills_extents\output\Scenrio of 30000 tonns",'*.mat'));

PP = shaperead("C:\Users\olapidot\Oil_spills_extents\shapesAteret\PowerPlants\PowerPlant.shp");

PP(1).Id = "Haifa Power plant";
PP(2).Id = "Hadera Power plant";
PP(3).Id = "Tel Aviv Power plant";
PP(4).Id = "Ashdod Power plant";
PP(5).Id = "Ashdod Power plant";
PP(6).Id = "Ashkelon Power plant";

% Load daily economic costs
EconomicKeys = readtable("EconomicKeys.xlsx");
economic_names = string(EconomicKeys.("AssetName"));
daily_costs = EconomicKeys.("LossPerDay_USDMillion_");

% Define projection
proj = projcrs(32636);

% Define thresholds and disruption method
lower_threshold = 1000;
upper_threshold = 10000;
disruption_method = "binary"; % "linear", "log-linear", "binary"

% Set variables
scenrio = string.empty;
station = string.empty;
hours = [];
max_conc = [];
potential_loss = [];

% Load concentration maps
for i = 1:size(listing,1)

    matid = listing(i).name;
    load(fullfile(listing(i).folder,matid),'Alldepth_conc_grided');

    disp(datetime('now'))
    disp(matid)

    for k = [1,2,3,4,6]

        disp(PP(k).Id)

        % Convert coordinates from UTM to lat/lon
        polylat = [];
        polylon = [];

        [polylat,polylon] = projinv(proj,PP(k).X,PP(k).Y);

        geoshow(polylat,polylon);

        % Original grid-cell intersection method
        lon = 31:0.01:36;
        lat = 31:0.01:36;

        d_lon = abs(lon(2)-lon(1));
        d_lat = abs(lat(2)-lat(1));

        pgon = polyshape(polylat,polylon);

        any_intercept_mask = false(501,501);

        rlim = [find(lat==(floor(min(polylat)*100)/100)), ...
                find(lat==(ceil(max(polylat)*100)/100))];

        clim = [find(lat==(floor(min(polylon)*100)/100)), ...
                find(lat==(ceil(max(polylon)*100)/100))];

        for r = min(rlim):max(rlim)
            for c = min(clim):max(clim)

                cell_lon = [lon(c),lon(c)+d_lon,lon(c)+d_lon,lon(c)];
                cell_lat = [lat(r),lat(r),lat(r)+d_lat,lat(r)+d_lat];

                cell_poly = polyshape(cell_lat,cell_lon);
                overlap_poly = intersect(pgon,cell_poly);

                if area(overlap_poly) > 0
                    any_intercept_mask(r,c) = true;
                end
            end
        end

        % Identify intersecting grid cells
        [row_ind,col_ind] = find(any_intercept_mask);

        sz = [size(Alldepth_conc_grided,1), ...
              size(Alldepth_conc_grided,2)];

        ind = sub2ind(sz,row_ind,col_ind);

        % Extract hourly concentrations
        if isempty(ind)

            exposure_hours = 0;
            maximum_concentration = 0;
            hourly_sum_conc = [];

        else

            % Original extraction method
            for s = 1:size(Alldepth_conc_grided,3)
                slice = Alldepth_conc_grided(:,:,s);
                hourly_sum_conc(:,s) = slice(ind);
            end

            % Original exposure calculation
            [~,col_above_trsh] = find(hourly_sum_conc > lower_threshold);
            ind_above_trsh = find(hourly_sum_conc > lower_threshold);

            if isempty(ind_above_trsh)

                maximum_concentration = 0;
                exposure_hours = 0;

            else

                maximum_concentration = max(hourly_sum_conc(ind_above_trsh));
                exposure_hours = nnz(unique(col_above_trsh));

            end
        end

        % Calculate hourly concentration for economic assessment
        if isempty(hourly_sum_conc)

            C = zeros(size(Alldepth_conc_grided,3),1);

        else

            % Maximum concentration across intersecting cells for each hour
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

        end

        % Match power plant name with economic cost
        station_name = string(PP(k).Id);
        cost_index = find(economic_names == station_name,1);

        if isempty(cost_index)
            daily_cost = NaN;
        else
            daily_cost = daily_costs(cost_index);
        end

        % Calculate total potential economic loss
        hourly_cost = daily_cost / 24;
        total_loss = sum(hourly_cost .* f);

        %% Display results

        fprintf('Intersecting cells: %d\n',length(ind));
        fprintf('Exposure hours: %d\n',exposure_hours);
        fprintf('Maximum concentration: %.2f ppb\n',maximum_concentration);
        fprintf('Potential loss: %.4f million USD\n',total_loss);

        % Store results
        scenrio(end+1) = matid;
        station(end+1) = station_name;
        hours(end+1) = exposure_hours;
        max_conc(end+1) = maximum_concentration;
        potential_loss(end+1) = total_loss;

        clear hourly_sum_conc
        clear ind
        clear ind_above_trsh
        clear col_above_trsh

    end
end

% Create output table
T = table(scenrio(:),station(:),hours(:),max_conc(:), ...
          potential_loss(:), ...
          'VariableNames', ...
          {'scenrio','park','hours','max_conc','potential_loss'});

% Save results
output_filename = "PowerPlant_economic_summary_" + disruption_method + ".csv";

writetable(T,output_filename);
