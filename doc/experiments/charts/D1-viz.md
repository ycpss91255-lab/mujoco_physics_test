# D1-viz — Push visualization

Image thresholds, trace within 3% of steady lag, and color-segmented gap.

| Check | Isaac | Gazebo | MuJoCo | Law prediction | Verdict |
|---|---|---|---|---|---|
| gap | N/A (Historical Isaac trace has no calibrated pixel edges) | — | — | — | N/A / N/A / N/A |
| frame_checks | N/A (Historical Isaac trace has no full image statistics) | — | — | — | N/A / N/A / N/A |
| contact_lag | N/A (Historical Isaac trace has no synchronized contact measurement) | — | — | — | N/A / N/A / N/A |
| sample_time_0 | 1 (+0.0%) ✔ | 0.009 (+0.0%) ✔ | 0 (Δ 0) ✔ | Isaac 1 / Gazebo 0.009 / MuJoCo 0 | PASS / PASS / PASS |
| sample_time_1 | 1.23333 (+0.0%) ✔ | 0.153 (+0.0%) ✔ | 0.161 (+0.0%) ✔ | Isaac 1.23333 / Gazebo 0.153 / MuJoCo 0.161 | PASS / PASS / PASS |
| sample_time_2 | 1.45 (+0.0%) ✔ | 0.329 (+0.0%) ✔ | 0.321 (+0.0%) ✔ | Isaac 1.45 / Gazebo 0.329 / MuJoCo 0.321 | PASS / PASS / PASS |
| sample_time_3 | 1.68333 (+0.0%) ✔ | 0.489 (+0.0%) ✔ | 0.482 (+0.0%) ✔ | Isaac 1.68333 / Gazebo 0.489 / MuJoCo 0.482 | PASS / PASS / PASS |
| lag_3 | 4.97793 (-37.8%) ✘ | — | — | 8 | FAIL / N/A / N/A |
| sample_time_4 | 1.9 (+0.0%) ✔ | 0.649 (+0.0%) ✔ | 0.643 (+0.0%) ✔ | Isaac 1.9 / Gazebo 0.649 / MuJoCo 0.643 | PASS / PASS / PASS |
| lag_4 | 4.97793 (-37.8%) ✘ | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ | 8 | FAIL / PASS / PASS |
| sample_time_5 | 2.13333 (+0.0%) ✔ | 0.809 (+0.0%) ✔ | 0.803 (+0.0%) ✔ | Isaac 2.13333 / Gazebo 0.809 / MuJoCo 0.803 | PASS / PASS / PASS |
| lag_5 | 4.97793 (-37.8%) ✘ | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ | 8 | FAIL / PASS / PASS |
| sample_time_6 | 2.35 (+0.0%) ✔ | 0.969 (+0.0%) ✔ | 0.964 (+0.0%) ✔ | Isaac 2.35 / Gazebo 0.969 / MuJoCo 0.964 | PASS / PASS / PASS |
| lag_6 | 4.97816 (-37.8%) ✘ | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ | 8 | FAIL / PASS / PASS |
| sample_time_7 | 2.58333 (+0.0%) ✔ | 1.129 (+0.0%) ✔ | 1.125 (+0.0%) ✔ | Isaac 2.58333 / Gazebo 1.129 / MuJoCo 1.125 | PASS / PASS / PASS |
| lag_7 | 4.97825 (-37.8%) ✘ | 8 (-0.0%) ✔ | 8 (-0.0%) ✔ | 8 | FAIL / PASS / PASS |
| sample_time_8 | 2.8 (+0.0%) ✔ | 1.289 (+0.0%) ✔ | 1.285 (+0.0%) ✔ | Isaac 2.8 / Gazebo 1.289 / MuJoCo 1.285 | PASS / PASS / PASS |
| lag_8 | 4.97821 (-37.8%) ✘ | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ | 8 | FAIL / PASS / PASS |
| sample_time_9 | 3.03333 (+0.0%) ✔ | 1.449 (+0.0%) ✔ | 1.446 (+0.0%) ✔ | Isaac 3.03333 / Gazebo 1.449 / MuJoCo 1.446 | PASS / PASS / PASS |
| sample_time_10 | 3.25 (+0.0%) ✔ | 1.609 (+0.0%) ✔ | 1.606 (+0.0%) ✔ | Isaac 3.25 / Gazebo 1.609 / MuJoCo 1.606 | PASS / PASS / PASS |
| sample_time_11 | 3.48333 (+0.0%) ✔ | 1.769 (+0.0%) ✔ | 1.767 (+0.0%) ✔ | Isaac 3.48333 / Gazebo 1.769 / MuJoCo 1.767 | PASS / PASS / PASS |
| sample_time_12 | 3.7 (+0.0%) ✔ | 1.929 (+0.0%) ✔ | 1.928 (+0.0%) ✔ | Isaac 3.7 / Gazebo 1.929 / MuJoCo 1.928 | PASS / PASS / PASS |
| sample_time_13 | 3.93333 (+0.0%) ✔ | 2.089 (+0.0%) ✔ | 2.088 (+0.0%) ✔ | Isaac 3.93333 / Gazebo 2.089 / MuJoCo 2.088 | PASS / PASS / PASS |
| sample_time_14 | 4.15 (+0.0%) ✔ | 2.249 (+0.0%) ✔ | 2.249 (+0.0%) ✔ | Isaac 4.15 / Gazebo 2.249 / MuJoCo 2.249 | PASS / PASS / PASS |
| sample_time_15 | 4.38333 (+0.0%) ✔ | 2.409 (+0.0%) ✔ | 2.41 (+0.0%) ✔ | Isaac 4.38333 / Gazebo 2.409 / MuJoCo 2.41 | PASS / PASS / PASS |
| sample_time_16 | 4.6 (+0.0%) ✔ | 2.569 (+0.0%) ✔ | 2.57 (+0.0%) ✔ | Isaac 4.6 / Gazebo 2.569 / MuJoCo 2.57 | PASS / PASS / PASS |
| sample_time_17 | 4.83333 (+0.0%) ✔ | 2.729 (+0.0%) ✔ | 2.731 (+0.0%) ✔ | Isaac 4.83333 / Gazebo 2.729 / MuJoCo 2.731 | PASS / PASS / PASS |
| sample_time_18 | 5.05 (+0.0%) ✔ | 2.889 (+0.0%) ✔ | 2.892 (+0.0%) ✔ | Isaac 5.05 / Gazebo 2.889 / MuJoCo 2.892 | PASS / PASS / PASS |
| sample_time_19 | 5.28333 (+0.0%) ✔ | 3.049 (+0.0%) ✔ | 3.052 (+0.0%) ✔ | Isaac 5.28333 / Gazebo 3.049 / MuJoCo 3.052 | PASS / PASS / PASS |
| sample_time_20 | 5.5 (+0.0%) ✔ | 3.209 (+0.0%) ✔ | 3.213 (+0.0%) ✔ | Isaac 5.5 / Gazebo 3.209 / MuJoCo 3.213 | PASS / PASS / PASS |
| sample_time_21 | 5.73333 (+0.0%) ✔ | 3.369 (+0.0%) ✔ | 3.374 (+0.0%) ✔ | Isaac 5.73333 / Gazebo 3.369 / MuJoCo 3.374 | PASS / PASS / PASS |
| sample_time_22 | 5.95 (+0.0%) ✔ | 3.529 (+0.0%) ✔ | 3.534 (+0.0%) ✔ | Isaac 5.95 / Gazebo 3.529 / MuJoCo 3.534 | PASS / PASS / PASS |
| sample_time_23 | 6.18333 (+0.0%) ✔ | 3.689 (+0.0%) ✔ | 3.695 (+0.0%) ✔ | Isaac 6.18333 / Gazebo 3.689 / MuJoCo 3.695 | PASS / PASS / PASS |
| sample_time_24 | 6.4 (+0.0%) ✔ | 3.849 (+0.0%) ✔ | 3.855 (+0.0%) ✔ | Isaac 6.4 / Gazebo 3.849 / MuJoCo 3.855 | PASS / PASS / PASS |
| sample_time_25 | 6.63333 (+0.0%) ✔ | 4.009 (+0.0%) ✔ | 4.016 (+0.0%) ✔ | Isaac 6.63333 / Gazebo 4.009 / MuJoCo 4.016 | PASS / PASS / PASS |
| sample_time_26 | 6.85 (+0.0%) ✔ | 4.169 (+0.0%) ✔ | 4.177 (+0.0%) ✔ | Isaac 6.85 / Gazebo 4.169 / MuJoCo 4.177 | PASS / PASS / PASS |
| sample_time_27 | 7.08333 (+0.0%) ✔ | 4.345 (+0.0%) ✔ | 4.337 (+0.0%) ✔ | Isaac 7.08333 / Gazebo 4.345 / MuJoCo 4.337 | PASS / PASS / PASS |
| sample_time_28 | 7.3 (+0.0%) ✔ | 4.505 (+0.0%) ✔ | 4.498 (+0.0%) ✔ | Isaac 7.3 / Gazebo 4.505 / MuJoCo 4.498 | PASS / PASS / PASS |
| sample_time_29 | 7.53333 (+0.0%) ✔ | 4.665 (+0.0%) ✔ | 4.659 (+0.0%) ✔ | Isaac 7.53333 / Gazebo 4.665 / MuJoCo 4.659 | PASS / PASS / PASS |
| sample_time_30 | 7.75 (+0.0%) ✔ | 4.825 (+0.0%) ✔ | 4.819 (+0.0%) ✔ | Isaac 7.75 / Gazebo 4.825 / MuJoCo 4.819 | PASS / PASS / PASS |
| sample_time_31 | 7.98333 (+0.0%) ✔ | 4.985 (+0.0%) ✔ | 4.98 (+0.0%) ✔ | Isaac 7.98333 / Gazebo 4.985 / MuJoCo 4.98 | PASS / PASS / PASS |
| sample_time_32 | 1 (+0.0%) ✔ | 0.0087 (+0.0%) ✔ | 0 (Δ 0) ✔ | Isaac 1 / Gazebo 0.0087 / MuJoCo 0 | PASS / PASS / PASS |
| sample_time_33 | 1.23333 (+0.0%) ✔ | 0.1527 (+0.0%) ✔ | 0.1606 (+0.0%) ✔ | Isaac 1.23333 / Gazebo 0.1527 / MuJoCo 0.1606 | PASS / PASS / PASS |
| sample_time_34 | 1.45 (+0.0%) ✔ | 0.3287 (+0.0%) ✔ | 0.3213 (+0.0%) ✔ | Isaac 1.45 / Gazebo 0.3287 / MuJoCo 0.3213 | PASS / PASS / PASS |
| sample_time_35 | 1.68333 (+0.0%) ✔ | 0.4887 (+0.0%) ✔ | 0.4819 (+0.0%) ✔ | Isaac 1.68333 / Gazebo 0.4887 / MuJoCo 0.4819 | PASS / PASS / PASS |
| lag_35 | 0.000677903 (-99.9%) ✘ | — | — | 0.8 | FAIL / N/A / N/A |
| sample_time_36 | 1.9 (+0.0%) ✔ | 0.6487 (+0.0%) ✔ | 0.6426 (+0.0%) ✔ | Isaac 1.9 / Gazebo 0.6487 / MuJoCo 0.6426 | PASS / PASS / PASS |
| lag_36 | 0.000671148 (-99.9%) ✘ | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ | 0.8 | FAIL / PASS / PASS |
| sample_time_37 | 2.13333 (+0.0%) ✔ | 0.8087 (+0.0%) ✔ | 0.8032 (+0.0%) ✔ | Isaac 2.13333 / Gazebo 0.8087 / MuJoCo 0.8032 | PASS / PASS / PASS |
| lag_37 | 0.000670751 (-99.9%) ✘ | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ | 0.8 | FAIL / PASS / PASS |
| sample_time_38 | 2.35 (+0.0%) ✔ | 0.9687 (+0.0%) ✔ | 0.9639 (+0.0%) ✔ | Isaac 2.35 / Gazebo 0.9687 / MuJoCo 0.9639 | PASS / PASS / PASS |
| lag_38 | 0.000693798 (-99.9%) ✘ | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ | 0.8 | FAIL / PASS / PASS |
| sample_time_39 | 2.58333 (+0.0%) ✔ | 1.1287 (+0.0%) ✔ | 1.1245 (+0.0%) ✔ | Isaac 2.58333 / Gazebo 1.1287 / MuJoCo 1.1245 | PASS / PASS / PASS |
| lag_39 | 0.000663598 (-99.9%) ✘ | 0.8 (+0.0%) ✔ | 0.8 (+0.0%) ✔ | 0.8 | FAIL / PASS / PASS |
| sample_time_40 | 2.8 (+0.0%) ✔ | 1.2887 (+0.0%) ✔ | 1.2852 (+0.0%) ✔ | Isaac 2.8 / Gazebo 1.2887 / MuJoCo 1.2852 | PASS / PASS / PASS |
| lag_40 | 0.000686646 (-99.9%) ✘ | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ | 0.8 | FAIL / PASS / PASS |
| sample_time_41 | 3.03333 (+0.0%) ✔ | 1.4487 (+0.0%) ✔ | 1.4458 (+0.0%) ✔ | Isaac 3.03333 / Gazebo 1.4487 / MuJoCo 1.4458 | PASS / PASS / PASS |
| sample_time_42 | 3.25 (+0.0%) ✔ | 1.6087 (+0.0%) ✔ | 1.6065 (+0.0%) ✔ | Isaac 3.25 / Gazebo 1.6087 / MuJoCo 1.6065 | PASS / PASS / PASS |
| sample_time_43 | 3.48333 (+0.0%) ✔ | 1.7687 (+0.0%) ✔ | 1.7671 (+0.0%) ✔ | Isaac 3.48333 / Gazebo 1.7687 / MuJoCo 1.7671 | PASS / PASS / PASS |
| sample_time_44 | 3.7 (+0.0%) ✔ | 1.9287 (+0.0%) ✔ | 1.9277 (+0.0%) ✔ | Isaac 3.7 / Gazebo 1.9287 / MuJoCo 1.9277 | PASS / PASS / PASS |
| sample_time_45 | 3.93333 (+0.0%) ✔ | 2.0887 (+0.0%) ✔ | 2.0884 (+0.0%) ✔ | Isaac 3.93333 / Gazebo 2.0887 / MuJoCo 2.0884 | PASS / PASS / PASS |
| sample_time_46 | 4.15 (+0.0%) ✔ | 2.2487 (+0.0%) ✔ | 2.249 (+0.0%) ✔ | Isaac 4.15 / Gazebo 2.2487 / MuJoCo 2.249 | PASS / PASS / PASS |
| sample_time_47 | 4.38333 (+0.0%) ✔ | 2.4087 (+0.0%) ✔ | 2.4097 (+0.0%) ✔ | Isaac 4.38333 / Gazebo 2.4087 / MuJoCo 2.4097 | PASS / PASS / PASS |
| sample_time_48 | 4.6 (+0.0%) ✔ | 2.5687 (+0.0%) ✔ | 2.5703 (+0.0%) ✔ | Isaac 4.6 / Gazebo 2.5687 / MuJoCo 2.5703 | PASS / PASS / PASS |
| sample_time_49 | 4.83333 (+0.0%) ✔ | 2.7287 (+0.0%) ✔ | 2.731 (+0.0%) ✔ | Isaac 4.83333 / Gazebo 2.7287 / MuJoCo 2.731 | PASS / PASS / PASS |
| sample_time_50 | 5.05 (+0.0%) ✔ | 2.8887 (+0.0%) ✔ | 2.8916 (+0.0%) ✔ | Isaac 5.05 / Gazebo 2.8887 / MuJoCo 2.8916 | PASS / PASS / PASS |
| sample_time_51 | 5.28333 (+0.0%) ✔ | 3.0487 (+0.0%) ✔ | 3.0523 (+0.0%) ✔ | Isaac 5.28333 / Gazebo 3.0487 / MuJoCo 3.0523 | PASS / PASS / PASS |
| sample_time_52 | 5.5 (+0.0%) ✔ | 3.2087 (+0.0%) ✔ | 3.2129 (+0.0%) ✔ | Isaac 5.5 / Gazebo 3.2087 / MuJoCo 3.2129 | PASS / PASS / PASS |
| sample_time_53 | 5.73333 (+0.0%) ✔ | 3.3687 (+0.0%) ✔ | 3.3735 (+0.0%) ✔ | Isaac 5.73333 / Gazebo 3.3687 / MuJoCo 3.3735 | PASS / PASS / PASS |
| sample_time_54 | 5.95 (+0.0%) ✔ | 3.5287 (+0.0%) ✔ | 3.5342 (+0.0%) ✔ | Isaac 5.95 / Gazebo 3.5287 / MuJoCo 3.5342 | PASS / PASS / PASS |
| sample_time_55 | 6.18333 (+0.0%) ✔ | 3.6887 (+0.0%) ✔ | 3.6948 (+0.0%) ✔ | Isaac 6.18333 / Gazebo 3.6887 / MuJoCo 3.6948 | PASS / PASS / PASS |
| sample_time_56 | 6.4 (+0.0%) ✔ | 3.8487 (+0.0%) ✔ | 3.8555 (+0.0%) ✔ | Isaac 6.4 / Gazebo 3.8487 / MuJoCo 3.8555 | PASS / PASS / PASS |
| sample_time_57 | 6.63333 (+0.0%) ✔ | 4.0087 (+0.0%) ✔ | 4.0161 (+0.0%) ✔ | Isaac 6.63333 / Gazebo 4.0087 / MuJoCo 4.0161 | PASS / PASS / PASS |
| sample_time_58 | 6.85 (+0.0%) ✔ | 4.1847 (+0.0%) ✔ | 4.1768 (+0.0%) ✔ | Isaac 6.85 / Gazebo 4.1847 / MuJoCo 4.1768 | PASS / PASS / PASS |
| sample_time_59 | 7.08333 (+0.0%) ✔ | 4.3447 (+0.0%) ✔ | 4.3374 (+0.0%) ✔ | Isaac 7.08333 / Gazebo 4.3447 / MuJoCo 4.3374 | PASS / PASS / PASS |
| sample_time_60 | 7.3 (+0.0%) ✔ | 4.5047 (+0.0%) ✔ | 4.4981 (+0.0%) ✔ | Isaac 7.3 / Gazebo 4.5047 / MuJoCo 4.4981 | PASS / PASS / PASS |
| sample_time_61 | 7.53333 (+0.0%) ✔ | 4.6647 (+0.0%) ✔ | 4.6587 (+0.0%) ✔ | Isaac 7.53333 / Gazebo 4.6647 / MuJoCo 4.6587 | PASS / PASS / PASS |
| sample_time_62 | 7.75 (+0.0%) ✔ | 4.8247 (+0.0%) ✔ | 4.8194 (+0.0%) ✔ | Isaac 7.75 / Gazebo 4.8247 / MuJoCo 4.8194 | PASS / PASS / PASS |
| sample_time_63 | 7.98333 (+0.0%) ✔ | 4.9847 (+0.0%) ✔ | 4.98 (+0.0%) ✔ | Isaac 7.98333 / Gazebo 4.9847 / MuJoCo 4.98 | PASS / PASS / PASS |
| mean_lum_0 | — | 150.226 (Δ from band +0) ✔ | 128.597 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_0 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_0 | — | 23.9365 (+139.4%) ✔ | 56.2516 (+462.5%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_0 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_1 | — | 149.887 (Δ from band +0) ✔ | 128.572 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_1 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_1 | — | 24.7232 (+147.2%) ✔ | 56.2412 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_1 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_2 | — | 149.885 (Δ from band +0) ✔ | 128.559 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_2 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_2 | — | 24.7265 (+147.3%) ✔ | 56.2399 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_2 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_3 | — | 149.886 (Δ from band +0) ✔ | 128.548 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_3 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_3 | — | 24.7258 (+147.3%) ✔ | 56.2368 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_3 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_4 | — | 149.886 (Δ from band +0) ✔ | 128.535 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_4 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_4 | — | 24.7251 (+147.3%) ✔ | 56.235 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_4 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_4 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_5 | — | 148.349 (Δ from band +0) ✔ | 128.524 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_5 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_5 | — | 31.8264 (+218.3%) ✔ | 56.2332 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_5 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_5 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_6 | — | 145.858 (Δ from band +0) ✔ | 128.513 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_6 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_6 | — | 40.5041 (+305.0%) ✔ | 56.2322 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_6 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_6 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_7 | — | 144.033 (Δ from band +0) ✔ | 128.5 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_7 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_7 | — | 46.2392 (+362.4%) ✔ | 56.2314 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_7 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_7 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_8 | — | 142.183 (Δ from band +0) ✔ | 128.489 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_8 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_8 | — | 51.0422 (+410.4%) ✔ | 56.2301 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_8 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_8 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_9 | — | 140.347 (Δ from band +0) ✔ | 128.47 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_9 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_9 | — | 52.0779 (+420.8%) ✔ | 56.2371 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_9 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| lag_9 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ | 8 | N/A / PASS / PASS |
| gap_9 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_10 | — | 138.495 (Δ from band +0) ✔ | 128.439 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_10 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_10 | — | 52.09 (+420.9%) ✔ | 56.2366 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_10 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| lag_10 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ | 8 | N/A / PASS / PASS |
| gap_10 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_11 | — | 137.495 (Δ from band +0) ✔ | 128.441 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_11 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_11 | — | 52.0949 (+420.9%) ✔ | 56.2438 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_11 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| lag_11 | — | 8 (+0.0%) ✔ | 8 (+0.0%) ✔ | 8 | N/A / PASS / PASS |
| gap_11 | — | 13 (Δ from band +0) ✔ | 13 (Δ from band +0) ✔ | Gazebo [10.9505, 14.9505] / MuJoCo [11.7798, 15.7798] | N/A / PASS / PASS |
| mean_lum_12 | — | 138.328 (Δ from band +0) ✔ | 128.4 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_12 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_12 | — | 52.1406 (+421.4%) ✔ | 56.269 (+462.7%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_12 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_13 | — | 139.525 (Δ from band +0) ✔ | 128.38 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_13 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_13 | — | 52.0947 (+420.9%) ✔ | 56.2848 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_13 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_14 | — | 139.513 (Δ from band +0) ✔ | 128.407 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_14 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_14 | — | 52.0975 (+421.0%) ✔ | 56.2849 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_14 | — | 119 (Δ from band +0) ✔ | 153 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_15 | — | 139.514 (Δ from band +0) ✔ | 128.433 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_15 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_15 | — | 52.0975 (+421.0%) ✔ | 56.2866 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_15 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_16 | — | 139.516 (Δ from band +0) ✔ | 128.44 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_16 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_16 | — | 52.0969 (+421.0%) ✔ | 56.2871 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_16 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_16 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_16 | — | 8.4904 (-0.0%) ✔ | 8.51143 (+0.2%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_16 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7443, 15.7443] / MuJoCo [12.6607, 16.6607] | N/A / PASS / PASS |
| mean_lum_17 | — | 139.516 (Δ from band +0) ✔ | 128.431 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_17 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_17 | — | 52.0969 (+421.0%) ✔ | 56.2831 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_17 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_17 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_17 | — | 8.49048 (-0.0%) ✔ | 8.57131 (+0.9%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_17 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7638, 16.7638] | N/A / PASS / PASS |
| mean_lum_18 | — | 139.518 (Δ from band +0) ✔ | 128.418 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_18 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_18 | — | 52.0966 (+421.0%) ✔ | 56.2844 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_18 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_18 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_18 | — | 8.4905 (-0.0%) ✔ | 8.53637 (+0.4%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_18 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7036, 16.7036] | N/A / PASS / PASS |
| mean_lum_19 | — | 139.517 (Δ from band +0) ✔ | 128.405 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_19 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_19 | — | 52.0968 (+421.0%) ✔ | 56.2863 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_19 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_19 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_19 | — | 8.4905 (-0.0%) ✔ | 8.55666 (+0.7%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_19 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7386, 16.7386] | N/A / PASS / PASS |
| mean_lum_20 | — | 139.515 (Δ from band +0) ✔ | 128.389 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_20 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_20 | — | 52.0971 (+421.0%) ✔ | 56.2901 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_20 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_20 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_20 | — | 8.4905 (-0.0%) ✔ | 8.56545 (+0.8%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_20 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7537, 16.7537] | N/A / PASS / PASS |
| mean_lum_21 | — | 139.513 (Δ from band +0) ✔ | 128.376 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_21 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_21 | — | 52.0976 (+421.0%) ✔ | 56.299 (+463.0%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_21 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_21 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_21 | — | 8.4905 (-0.0%) ✔ | 8.5342 (+0.4%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_21 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.6999, 16.6999] | N/A / PASS / PASS |
| mean_lum_22 | — | 139.515 (Δ from band +0) ✔ | 128.347 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_22 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_22 | — | 52.0972 (+421.0%) ✔ | 56.3028 (+463.0%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_22 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_22 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_22 | — | 8.4905 (-0.0%) ✔ | 8.53075 (+0.4%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_22 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.694, 16.694] | N/A / PASS / PASS |
| mean_lum_23 | — | 139.517 (Δ from band +0) ✔ | 128.316 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_23 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_23 | — | 52.0966 (+421.0%) ✔ | 56.3042 (+463.0%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_23 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_23 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_23 | — | 8.4905 (+0.0%) ✔ | 8.53292 (+0.4%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_23 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.6977, 16.6977] | N/A / PASS / PASS |
| mean_lum_24 | — | 139.517 (Δ from band +0) ✔ | 128.291 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_24 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_24 | — | 52.0967 (+421.0%) ✔ | 56.3065 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_24 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_24 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_24 | — | 8.4905 (+0.0%) ✔ | 8.54974 (+0.6%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_24 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7267, 16.7267] | N/A / PASS / PASS |
| mean_lum_25 | — | 139.516 (Δ from band +0) ✔ | 128.267 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_25 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_25 | — | 52.0969 (+421.0%) ✔ | 56.3077 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_25 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_25 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_25 | — | 8.4905 (+0.0%) ✔ | 8.50005 (+0.0%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_25 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.6411, 16.6411] | N/A / PASS / PASS |
| mean_lum_26 | — | 139.515 (Δ from band +0) ✔ | 128.241 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_26 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_26 | — | 52.0971 (+421.0%) ✔ | 56.3096 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_26 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_26 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_26 | — | 8.4905 (+0.0%) ✔ | 8.5252 (+0.3%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_26 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.6844, 16.6844] | N/A / PASS / PASS |
| mean_lum_27 | — | 139.515 (Δ from band +0) ✔ | 128.205 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_27 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_27 | — | 52.0972 (+421.0%) ✔ | 56.3099 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_27 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_27 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_27 | — | 8.4905 (+0.0%) ✔ | 8.54512 (+0.5%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_27 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7187, 16.7187] | N/A / PASS / PASS |
| mean_lum_28 | — | 139.515 (Δ from band +0) ✔ | 128.152 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_28 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_28 | — | 52.0971 (+421.0%) ✔ | 56.3082 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_28 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_28 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_28 | — | 8.4905 (+0.0%) ✔ | 8.57912 (+0.9%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_28 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7773, 16.7773] | N/A / PASS / PASS |
| mean_lum_29 | — | 139.518 (Δ from band +0) ✔ | 128.093 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_29 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_29 | — | 52.0965 (+421.0%) ✔ | 56.3078 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_29 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_29 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_29 | — | 8.4905 (+0.0%) ✔ | 8.574 (+0.9%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_29 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7684, 16.7684] | N/A / PASS / PASS |
| mean_lum_30 | — | 139.518 (Δ from band +0) ✔ | 128.043 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_30 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_30 | — | 52.0965 (+421.0%) ✔ | 56.3103 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_30 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_30 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_30 | — | 8.4905 (+0.0%) ✔ | 8.58334 (+1.0%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_30 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.7846, 16.7846] | N/A / PASS / PASS |
| mean_lum_31 | — | 139.514 (Δ from band +0) ✔ | 128.021 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_31 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_31 | — | 52.0974 (+421.0%) ✔ | 56.3116 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_31 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_31 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_31 | — | 8.4905 (+0.0%) ✔ | 8.52011 (+0.3%) ✔ | Gazebo 8.4905 / MuJoCo 8.4985 | N/A / PASS / PASS |
| gap_31 | — | 13 (Δ from band +0) ✔ | 14 (Δ from band +0) ✔ | Gazebo [11.7445, 15.7445] / MuJoCo [12.6756, 16.6756] | N/A / PASS / PASS |
| mean_lum_32 | — | 150.387 (Δ from band +0) ✔ | 128.597 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_32 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_32 | — | 23.6324 (+136.3%) ✔ | 56.2516 (+462.5%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_32 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_33 | — | 150.388 (Δ from band +0) ✔ | 128.57 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_33 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_33 | — | 23.6316 (+136.3%) ✔ | 56.2406 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_33 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_34 | — | 150.389 (Δ from band +0) ✔ | 128.558 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_34 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_34 | — | 23.6292 (+136.3%) ✔ | 56.2392 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_34 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_35 | — | 150.39 (Δ from band +0) ✔ | 128.546 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_35 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_35 | — | 23.6289 (+136.3%) ✔ | 56.2364 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_35 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_36 | — | 150.391 (Δ from band +0) ✔ | 128.534 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_36 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_36 | — | 23.6266 (+136.3%) ✔ | 56.2346 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_36 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_36 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_37 | — | 148.86 (Δ from band +0) ✔ | 128.522 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_37 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_37 | — | 31.0299 (+210.3%) ✔ | 56.2325 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_37 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_37 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_38 | — | 146.359 (Δ from band +0) ✔ | 128.511 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_38 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_38 | — | 39.9619 (+299.6%) ✔ | 56.2326 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_38 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_38 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_39 | — | 144.532 (Δ from band +0) ✔ | 128.499 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_39 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_39 | — | 45.826 (+358.3%) ✔ | 56.2307 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_39 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_39 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_40 | — | 142.695 (Δ from band +0) ✔ | 128.487 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_40 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_40 | — | 50.721 (+407.2%) ✔ | 56.2304 (+462.3%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_40 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| gap_40 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_41 | — | 140.85 (Δ from band +0) ✔ | 128.468 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_41 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_41 | — | 51.9746 (+419.7%) ✔ | 56.2366 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_41 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| lag_41 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ | 0.8 | N/A / PASS / PASS |
| gap_41 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_42 | — | 139.008 (Δ from band +0) ✔ | 128.434 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_42 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_42 | — | 51.9866 (+419.9%) ✔ | 56.236 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_42 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| lag_42 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ | 0.8 | N/A / PASS / PASS |
| gap_42 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_43 | — | 138.012 (Δ from band +0) ✔ | 128.441 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_43 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_43 | — | 51.9889 (+419.9%) ✔ | 56.2446 (+462.4%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_43 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| lag_43 | — | 0.8 (-0.0%) ✔ | 0.8 (-0.0%) ✔ | 0.8 | N/A / PASS / PASS |
| gap_43 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_44 | — | 138.835 (Δ from band +0) ✔ | 128.395 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_44 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_44 | — | 52.0189 (+420.2%) ✔ | 56.2716 (+462.7%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_44 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_45 | — | 139.942 (Δ from band +0) ✔ | 128.382 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_45 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_45 | — | 52.0181 (+420.2%) ✔ | 56.2846 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_45 | — | 119 (Δ from band +0) ✔ | 152 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_46 | — | 139.941 (Δ from band +0) ✔ | 128.411 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_46 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_46 | — | 52.0181 (+420.2%) ✔ | 56.2845 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_46 | — | 119 (Δ from band +0) ✔ | 173 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_47 | — | 139.944 (Δ from band +0) ✔ | 128.435 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_47 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_47 | — | 52.0175 (+420.2%) ✔ | 56.2857 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_47 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| mean_lum_48 | — | 139.946 (Δ from band +0) ✔ | 128.438 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_48 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_48 | — | 52.0169 (+420.2%) ✔ | 56.2875 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_48 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_48 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_48 | — | 0.804905 (-0.0%) ✔ | 0.802336 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_48 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_49 | — | 139.942 (Δ from band +0) ✔ | 128.429 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_49 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_49 | — | 52.0179 (+420.2%) ✔ | 56.2823 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_49 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_49 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_49 | — | 0.804905 (-0.0%) ✔ | 0.803147 (-0.2%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_49 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_50 | — | 139.942 (Δ from band +0) ✔ | 128.416 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_50 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_50 | — | 52.018 (+420.2%) ✔ | 56.2832 (+462.8%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_50 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_50 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_50 | — | 0.804905 (-0.0%) ✔ | 0.802176 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_50 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_51 | — | 139.942 (Δ from band +0) ✔ | 128.404 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_51 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_51 | — | 52.018 (+420.2%) ✔ | 56.2859 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_51 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_51 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_51 | — | 0.804905 (-0.0%) ✔ | 0.813302 (+1.0%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_51 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_52 | — | 139.942 (Δ from band +0) ✔ | 128.386 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_52 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_52 | — | 52.018 (+420.2%) ✔ | 56.2922 (+462.9%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_52 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_52 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_52 | — | 0.804905 (-0.0%) ✔ | 0.801398 (-0.4%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_52 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_53 | — | 139.943 (Δ from band +0) ✔ | 128.371 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_53 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_53 | — | 52.0178 (+420.2%) ✔ | 56.2986 (+463.0%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_53 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_53 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_53 | — | 0.804905 (-0.0%) ✔ | 0.804082 (-0.1%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_53 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_54 | — | 139.945 (Δ from band +0) ✔ | 128.343 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_54 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_54 | — | 52.0171 (+420.2%) ✔ | 56.3039 (+463.0%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_54 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_54 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_54 | — | 0.804905 (-0.0%) ✔ | 0.80241 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_54 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_55 | — | 139.945 (Δ from band +0) ✔ | 128.314 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_55 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_55 | — | 52.0172 (+420.2%) ✔ | 56.3026 (+463.0%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_55 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_55 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_55 | — | 0.804905 (-0.0%) ✔ | 0.804024 (-0.1%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_55 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_56 | — | 139.941 (Δ from band +0) ✔ | 128.287 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_56 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_56 | — | 52.0183 (+420.2%) ✔ | 56.3071 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_56 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_56 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_56 | — | 0.804905 (-0.0%) ✔ | 0.802425 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_56 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_57 | — | 139.941 (Δ from band +0) ✔ | 128.264 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_57 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_57 | — | 52.0183 (+420.2%) ✔ | 56.3071 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_57 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_57 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_57 | — | 0.804905 (-0.0%) ✔ | 0.802154 (-0.4%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_57 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_58 | — | 139.944 (Δ from band +0) ✔ | 128.238 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_58 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_58 | — | 52.0175 (+420.2%) ✔ | 56.309 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_58 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_58 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_58 | — | 0.804905 (-0.0%) ✔ | 0.802398 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_58 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_59 | — | 139.944 (Δ from band +0) ✔ | 128.199 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_59 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_59 | — | 52.0174 (+420.2%) ✔ | 56.3093 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_59 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_59 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_59 | — | 0.804905 (-0.0%) ✔ | 0.804171 (-0.1%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_59 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_60 | — | 139.944 (Δ from band +0) ✔ | 128.145 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_60 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_60 | — | 52.0175 (+420.2%) ✔ | 56.308 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_60 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_60 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_60 | — | 0.804905 (-0.0%) ✔ | 0.802271 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_60 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_61 | — | 139.943 (Δ from band +0) ✔ | 128.083 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_61 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_61 | — | 52.0177 (+420.2%) ✔ | 56.309 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_61 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_61 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_61 | — | 0.804905 (-0.0%) ✔ | 0.809749 (+0.6%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_61 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_62 | — | 139.942 (Δ from band +0) ✔ | 128.039 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_62 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_62 | — | 52.018 (+420.2%) ✔ | 56.3104 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_62 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_62 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_62 | — | 0.804905 (-0.0%) ✔ | 0.809213 (+0.5%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_62 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| mean_lum_63 | — | 139.941 (Δ from band +0) ✔ | 128.018 (Δ from band +0) ✔ | [12, 245] | N/A / PASS / PASS |
| nonblack_frac_63 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [0.5, 1] | N/A / PASS / PASS |
| channel_std_63 | — | 52.0183 (+420.2%) ✔ | 56.3113 (+463.1%) ✔ | 10 | N/A / PASS / PASS |
| lum_span_63 | — | 119 (Δ from band +0) ✔ | 175 (Δ from band +0) ✔ | [40, 255] | N/A / PASS / PASS |
| contact_63 | — | true ✔ | true ✔ | true | N/A / PASS / PASS |
| lag_63 | — | 0.804905 (-0.0%) ✔ | 0.802275 (-0.3%) ✔ | Gazebo 0.804905 / MuJoCo 0.804985 | N/A / PASS / PASS |
| gap_63 | — | 1 (Δ from band +0) ✔ | 1 (Δ from band +0) ✔ | [-1, 2] | N/A / PASS / PASS |
| **Law pass** | **FAIL** | **PASS** | **PASS** | | |

The time series uses committed visual frame samples.

- [Displacement](assets/D1-viz-displacement.png)
- [Object speed](assets/D1-viz-object-speed.png)
- [Position error](assets/D1-viz-position-error.png)
- [Position](assets/D1-viz-position.png)
- [Result video](https://github.com/user-attachments/assets/6e16c231-a881-4e6b-9ccc-aacf9dfb9435)
