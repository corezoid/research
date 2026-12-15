# From Prediction to Commitment
## Reproducible checks for version 5.2

The files verify.py and results.txt are unchanged from Commitment_Reproduction_v5_2.zip. Section 9 reports the results of these checks.

Run `python3 verify.py` with Python 3.10 or later. The script uses only the Python standard library. Compare the output with results.txt. A successful run ends in PASS. The Python version and the last digits of floating-point results may vary across systems.

In interleaved(), the initial balance of 8 triggers integer division of each wave’s total cap by two. In packing(), the program compares the scenario probability with the smaller of one and the fractional cover cost. A separate assertion compares the untruncated cost with the packing optimum at the largest attainable loss below the strict reserve.

The checks cover the finite instances specified in the paper. They do not simulate a payment provider or test external settlement.
