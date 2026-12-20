% OpenBench Lab reference benchmark. Run from any folder in MATLAB.
% Script uses MATLAB's built-in cumtrapz, not Simscape block execution.
base = fileparts(mfilename('fullpath'));
for id = ["a","b"]
    D = readtable(fullfile(base,"..","web","sample_cell_"+id+".csv"));
    t = D.time_s; v = D.voltage_v; i = D.current_ma;
    k = find(v <= 2.2,1);
    if k == 1
        t=t(1); v=v(1); i=i(1);
    elseif ~isempty(k)
        f=(v(k-1)-2.2)/(v(k-1)-v(k));
        t=[t(1:k-1);t(k-1)+f*(t(k)-t(k-1))];
        i=[i(1:k-1);i(k-1)+f*(i(k)-i(k-1))];
        v=[v(1:k-1);2.2];
    end
    q=cumtrapz(t,i)/3600;
    e=cumtrapz(t,v.*i)/3600;
    delivered=100*q/9; soc=100-delivered;
    T=table(t-t(1),v,i,q,e,delivered,soc,'VariableNames', ...
        {'elapsed_s','voltage_v','current_ma','capacity_mah','energy_mwh','delivered_pct','soc_pct'});
    ref=readtable(fullfile(base,"benchmark_expected_"+id+".csv"));
    err=max(abs(T{:,:}-ref{:,:}),[],1);
    assert(all(err<=1e-9),'Benchmark mismatch');
    fprintf('Cell %s: %d points; max absolute error %.12g; PASS\n',id,height(T),max(err));
end
