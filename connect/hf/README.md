# connect/hf: P-014, short-range HF paths from WSPR data

Code for [protocol P-014](../../docs/protocols/P-014_hf_short_range_wspr.md). Standard library only.

```
python3 p014_fetch.py /tmp/p014_raw        # downloads aggregates from db1.wspr.live (outside the repo)
python3 p014_analyse.py /tmp/p014_raw OUT  # writes success_by_hour.csv, snr_by_block.csv, summary.json
python3 -m unittest test_p014              # checks on synthetic data, no network
```

Raw WSPR data are not committed: the database's licence terms have not been checked. Call signs are replaced by integers in memory and never written out.
