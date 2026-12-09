(* Three small numerical tasks: Newton's method, trapezoidal rule, statistics. *)
newton[f_, df_, x0_, tol_ : 10.^-12] := Module[{x = x0, step, k = 0},
  While[True,
    k++; step = f[x]/df[x]; x -= step;
    If[Abs[step] < tol || k >= 50, Break[]]];
  If[Abs[step] >= tol, Print["no convergence"]; Exit[1]];
  {x, k}]

trapezoid[f_, a_, b_, n_] := With[{h = (b - a)/n},
  h (Total[f /@ (a + h Range[1, n - 1])] + (f[a] + f[b])/2)]

(* Fixed number of decimals, formatted as plain text in both notebooks and wolframscript *)
fmt[x_, d_] := ToString[NumberForm[x, {Infinity, d}, NumberPadding -> {"", "0"}], OutputForm]

{root, iters} = newton[#^3 - 2 # - 5 &, 3 #^2 - 2 &, 2.];
Print["Newton:     root = ", fmt[root, 15], " (", iters, " iterations)"]
Print["Trapezoid:  integral = ", fmt[trapezoid[Sin, 0., N[Pi], 100], 15], " (n = 100)"]

(* Read yield.txt from the folder of this file, as a script or in a notebook *)
here = If[$InputFileName =!= "", DirectoryName[$InputFileName],
          Quiet[Check[NotebookDirectory[], Directory[]]]];
lines = Quiet[ReadList[FileNameJoin[{here, "yield.txt"}], String]];
If[lines === $Failed, Print["Cannot open yield.txt in ", here]; Exit[1]];
lines = Select[StringTrim /@ lines, # =!= "" &];
data = Quiet[Check[ToExpression /@ lines, $Failed]];
If[data === $Failed || !AllTrue[data, NumericQ[#] && Im[#] == 0 &] || Length[data] < 2,
   Print["Invalid or insufficient data in yield.txt"]; Exit[1]];
Print["Statistics: n = ", Length[data], ", mean = ", fmt[N[Mean[data]], 3],
      ", std = ", fmt[N[StandardDeviation[data]], 3]]
