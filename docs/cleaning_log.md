# Cleaning log

Source file: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_11.csv`

| rule                                                |   rows_removed |   pct_of_raw |
|:----------------------------------------------------|---------------:|-------------:|
| raw rows loaded                                     |         563777 |         0.00 |
| exact duplicate rows                                |              0 |         0.00 |
| cancelled flights                                   |            819 |         0.15 |
| diverted flights (route no longer matches schedule) |            545 |         0.10 |
| missing or blank tail number                        |              0 |         0.00 |
| missing delay or scheduled time                     |              0 |         0.00 |
| airport without a known time zone                   |            268 |         0.05 |
| unconvertible local time (ambiguous DST hour)       |             24 |         0.00 |
| rows kept                                           |         562121 |        99.71 |

Flights kept: 562,121; tails: 5,529; 2023-11-01 to 2023-11-30.
