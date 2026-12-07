## Detection on the 100-QR main set (flagged = Amber or Red)

| System | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| QR-Kavach v1.1 (+ finder check) | 94.0% | 100.0% | 88.0% | 93.6% |
| QR-Kavach v1.0 (as in report) | 89.0% | 100.0% | 78.0% | 87.6% |
| URL-only baseline | 56.0% | 100.0% | 12.0% | 21.4% |
| Keyword-only baseline | 78.0% | 100.0% | 56.0% | 71.8% |

Confusion matrix (QR-Kavach v1.1): TP=44 FN=6 FP=0 TN=50

## Scams flagged by group

| Scam group | Count | v1.1 | v1.0 | URL-only | Keyword-only |
|---|---:|---:|---:|---:|---:|
| refund_prize_upi | 20 | 20 | 20 | 0 | 20 |
| org_name_mismatch | 12 | 12 | 12 | 0 | 3 |
| unknown_handle | 6 | 0 | 0 | 0 | 0 |
| malicious_url | 6 | 6 | 6 | 6 | 5 |
| sticker_over_qr | 6 | 6 | 1 | 0 | 0 |
| evasive (extra) | 5 | 0 | 0 | 0 | 0 |

Decoded: 100 of 100 main-set images. Sticker images with both codes found: 1 of 6. Mean time per image: 66.8 ms.

Missed scams: q083_unknown_handle.png (green 25), q084_unknown_handle.png (green 20), q085_unknown_handle.png (green 25), q086_unknown_handle.png (green 26), q087_unknown_handle.png (green 20), q088_unknown_handle.png (green 25), x101_evasive.png (green 1), x102_evasive.png (green 0), x103_evasive.png (green 0), x104_evasive.png (green 0), x105_evasive.png (green 0)
