function mrta_run(request_path)
    % I/O only: the allocation and repair algorithms remain in upstream/.
    request = jsondecode(fileread(request_path));
    data = jsondecode(fileread(request.scenario));
    addpath(genpath(request.upstream));
    result = struct('status', 'error', 'error', '', 'compatibility', {{}});
    try
        if exist('OCTAVE_VERSION', 'builtin')
            result.runtime = ['GNU Octave ' OCTAVE_VERSION];
            % Octave sortrows uses negative column indices for descending order.
            % Work on a temporary copy; never modify the pinned original.
            source = fileread(fullfile(request.upstream, 'src', 'heuristicTaskAllocator.m'));
            before = "sortrows([Task(allocation_order(1, :)).reward]', [1, 2, 3, 4, 5, 6], 'descend')";
            after = "sortrows([Task(allocation_order(1, :)).reward]', -[1, 2, 3, 4, 5, 6])";
            if isempty(strfind(source, before))
                error('Pinned sortrows compatibility target was not found');
            end
            compat = fullfile(fileparts(request.output), 'octave_compat');
            mkdir(compat);
            write_text(fullfile(compat, 'heuristicTaskAllocator.m'), strrep(source, before, after));
            addpath(compat, '-begin');
            result.compatibility{end+1} = 'sortrows descending syntax in a temporary copy';
            if exist('width', 'file') == 0 && exist('width', 'builtin') == 0
                write_text(fullfile(compat, 'width.m'), sprintf('function n=width(x)\nn=size(x,2);\nend\n'));
                result.compatibility{end+1} = 'width(matrix) = size(matrix,2)';
            end
        else
            result.runtime = ['MATLAB ' version];
        end
        Agent = reshape(data.agents, 1, []);
        Task = reshape(data.tasks, 1, []);
        for a = 1:length(Agent)
            Agent(a).Ft_saf = 0; % Computed by upstream getConstantScenarioValues.
        end
        for t = 1:length(Task)
            Task(t).Hr = reshape(Task(t).Hr, 1, []);
        end
        rng(request.seed, 'twister');
        tic;
        [Agent, Task, Synchs, Relays] = heuristicTaskAllocator(Agent, Task, 1, request.version, []);
        result.planning_seconds = toc;
        if isempty(Synchs)
            Synchs = zeros(4, 0);
        end
        if isempty(Relays)
            Relays = zeros(4, 0);
        end
        result.initial_agents = Agent;
        result.initial_tasks = Task;
        result.repairs = struct('delay', {}, 'repaired', {}, 'replanned', {}, 'seconds', {});
        result.status = 'planned';
        delays = request.delays;
        if ~isempty(delays) && isvector(delays)
            delays = reshape(delays, 1, []);
        end
        for k = 1:size(delays, 1)
            delay = delays(k, :);
            if numel(delay) ~= 3 || delay(2) > length(Agent) || delay(3) > length(Agent(delay(2)).queue)-1
                error('Delay refers to a missing robot or allocated slot');
            end
            tic;
            [Agent, Task, repaired] = planRepair(Agent, Task, Synchs, Relays, delay);
            replanned = false;
            if ~repaired && request.replan_on_failure
                [Agent, Task, Synchs, Relays] = heuristicTaskAllocator(Agent, Task, 1, 13, delay);
                replanned = true;
            end
            result.repairs(k) = struct('delay', delay, 'repaired', logical(repaired), ...
                'replanned', replanned, 'seconds', toc);
            if ~repaired && ~replanned
                result.status = 'repair_failed';
                break;
            end
        end
        result.agents = Agent;
        result.tasks = Task;
        result.synchronizations = Synchs;
        result.relays = Relays;
    catch err
        result.status = 'error';
        result.error = err.message;
    end
    write_text(request.output, jsonencode(result));
end

function write_text(path, value)
    fid = fopen(path, 'w');
    if fid < 0
        error(['Cannot write ' path]);
    end
    cleanup = onCleanup(@() fclose(fid));
    fprintf(fid, '%s', value);
end
