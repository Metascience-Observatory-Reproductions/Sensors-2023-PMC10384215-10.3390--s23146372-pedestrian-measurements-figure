% Regenerate the 100 plotted points of Figure 8b ("Measurements") in MATLAB / GNU Octave.
% The recipe is what the authors' MATLAB script would need: default generator (seed 5489),
% skip 240 draws, then for each of five rectangles 20 x values followed by 20 y values.
% Compares with the point positions read from the article PDF (axis units), tolerance 0.002.
if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
name = 'Sensors-2023-PMC10384215-10.3390--s23146372-pedestrian-measurements-figure.csv';
T = dlmread(name, ',', 1, 0);          % columns: marker cluster point rect(4) page(2) x/m y/m
px = T(:, 10); py = T(:, 11);
tol = 0.002;
rects = [307 32 255 88; 589 30 253 91; 445 28 315 78; 289 24 303 70; 616 27 256 87];  % x0 w y0 h
rand(240, 1);
gx = zeros(100, 1); gy = zeros(100, 1);
for c = 1:5
  idx = (c - 1) * 20 + (1:20);
  gx(idx) = rects(c, 1) + rects(c, 2) * rand(20, 1);
  gy(idx) = rects(c, 3) + rects(c, 4) * rand(20, 1);
end
ok = nnz(abs(px - gx) <= tol) + nnz(abs(py - gy) <= tol);
fprintf('largest difference %.2e axis units\n', max(abs([px - gx; py - gy])));
fprintf('%d of 200 plotted coordinates reproduced within %g axis units in MATLAB/Octave\n', ok, tol);
