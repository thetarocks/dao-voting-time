# When Does Voting Power Arrive?

Run from this directory with Python 3.9 and the pinned dependencies. Work on a copy because scripts regenerate tables in place.

    python3 -m pip install -r requirements.txt
    python3 verify.py
    python3 audit.py

These commands require no ballot downloads. They check the Gitcoin counts, consistency of shared draws and leave-one-out estimates, then print the checkpoint statistics and per-DAO simulation comparisons. history_*.csv records absolute errors by target in percentage points. zero assumes equal progress, local uses the same DAO, and pool uses all earlier closed votes. The row excluding Arbitrum filters targets after prediction.

## Rebuild from ballots

Obtain the cross_dao recovery materials from https://github.com/thetarocks/four-dao-power-law-voting . Place cross_dao_manifest.json in the input directory, and recovery_audit.csv plus one <proposal ID>.csv per proposal under recovered_ballots therein. The archived checksums must match for an exact reconstruction. The manifest and audit are supplied here. Individual ballot files are omitted. New exports may differ.

Download https://github.com/sjn39/DAOs_Discourse_Voting_Dataset/blob/727168dc5acd9979b789e914529134d0e7f53598/gitcoin.zip and put all 13 Snapshot vote reports from report_links.csv beside it as ui-report-<proposal ID>.csv. Compare their SHA256 hashes with the supplied report_links.csv before running.

    python3 study.py /path/to/cross_dao
    python3 benchmark.py /path/to/cross_dao
    python3 shared.py /path/to/cross_dao
    python3 gitcoin_test.py /path/to/gitcoin.zip
    python3 overlap.py /path/to/gitcoin.zip /path/to/cross_dao
    python3 verify.py
    python3 audit.py

results.csv stores shares as fractions and gaps in percentage points. timing_components.csv and external.csv use contrib for adjusted quarter gap in points and area for delay in percent of duration. shared_only and shared_without use the same 2,000 draws as shared_all. shuffles.csv uses independent permutations. gitcoin_null.csv uses separate shared priorities. overlap.csv excludes all prior addresses in its disjoint rows. All tests are exploratory.
