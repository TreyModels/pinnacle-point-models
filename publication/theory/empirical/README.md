# Empirical confrontation: procedural-unit accessibility
Source: Paige & Perreault (2024), PNAS, https://doi.org/10.1073/pnas.2319175121 .
Data and upstream processing: https://github.com/jnpaige/Evolution_of_technological_complexity_analysis/tree/1ef77fd5dd81b63ba07b168cc010c5bede8b09c3 .
The upstream CSV contains 74 rows, 64 archaeological and ten comparison rows, and **32** binary PU fields, with no missing PU cells. Ages are in ka. The maximum PU count is 18, at Sujula. These are the actual deposited data dimensions, which differ from the proposed protocol's 33 and 19. One archaeological-coded row is explicitly described as a Hawaiian adze reconstruction; we retain it to match the upstream Arch filter. There is no taxon field.

## Results
The chronological global empty-start model yields a mean raw PU count of 4.57 (14 rows) before 600 ka and 10.44 (50 rows) afterward (including Holocene records). Mean bottleneck across age draws increases only from 2.04 to 2.10. All 50 post-threshold targets have midpoint bottleneck <=6. This shows that the observed PU repertoire is compatible with small successive steps if all older sequences are accessible and PUs are perfectly reusable.
However, the observed post-threshold mean bottleneck (2.100) is indistinguishable from or higher than the fixed-margin null (2.049, lower-tail p=0.930), age-permutation null (2.565, p=0.118), and count-matched age-permutation null (2.112, p=0.505). Relative scaffold gain is 0.784 versus 0.789 (fixed margins), 0.659 (unconstrained age shuffle, upper-tail p=0.002), and 0.783 (count-matched shuffle, p=0.393). The apparent temporal gain vanishes when raw count is controlled. Thus there is no positive evidence here for a special arrangement of prerequisites beyond PU frequency and chronological complexity.
Access restrictions matter strongly: contemporaneous date midpoints with older records strictly required yield mean 5.28 (regional cumulative), 6.20 (regional 500 ka window) and 8.20 (regional 100 ka window); fraction <=6 falls to 0.82, 0.82 and 0.26. These are estimates conditional on coarse geographic strata and assumed transfer, not contact measurements. The dataset is sparse and discards order, difficulty, and organics. Historical paths and retention cannot be identified from these records alone.

## Reproduce
    curl -fsSL 'https://raw.githubusercontent.com/jnpaige/Evolution_of_technological_complexity_analysis/1ef77fd5dd81b63ba07b168cc010c5bede8b09c3/Paige%20and%20Perreault%20Dataset.csv' -o /tmp/paige-data.csv
    shasum -a 256 /tmp/paige-data.csv
    python3 test_solver.py /tmp/paige-data.csv
    python3 analyze.py /tmp/paige-data.csv
    python3 figure.py
Expected source SHA256: 743632fd9fca95971401f8f267ccccdb10d258bd11d98493cc8b60a1fa4a03d5.
The solver passed 1,000 exact exhaustive graph comparisons. Main results include all 24 sensitivity configurations, 200 age draws per configuration, and 500 realizations of each of three nulls. Assembly cost is constant and shifts all bottlenecks by one by construction. Curveball samples independently start at the observed matrix and perform 20*n attempted trades. Age intervals are sampled for observed date uncertainty; nulls use midpoint ages as specified. Regional strata are coarse geographic approximations from coordinates. No external release or manuscript alteration yet. For an archaeological interpretation, the results are a limitation on the proposed empirical argument and motivate testing genuinely ordered component histories with independent retention outcomes.
