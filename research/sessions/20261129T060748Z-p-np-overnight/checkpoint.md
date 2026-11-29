# Resume checkpoint

Iteration 6 cleanup: propagated the C5 size correction into the iteration-3 note's coverage and limits sections (degree <= log2(n) is now proved incomplete; the old text still said log2(n)-1 and described the open region as n-1 moments). Note now states the frontier correctly: n<=6 settled at K*(n)=n, n>=7 open on floor(log2 n)<k<n. Re-ran verify_pte_moment_barrier.py, exit 0.
