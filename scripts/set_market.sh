#!/bin/bash
# Switch QuantaAlpha and AlphaAgent between the Chinese market (CSI300) and the US market (S&P 500).
# Usage: scripts/set_market.sh cn|us     (changes 4 backtest configs and the two .env files in place; no run may be active)
# The first call saves the current (cn) files as *.cn; "cn" restores them.
# US: region us, market sp500, no price limit, benchmark = equal-weight mean of 30 long-lived index members
# (our US data have no index series), price files */data_full_us.
ROOT=/path/to/alpha-check
QT=$ROOT/third_party/QuantaAlpha/quantaalpha/factors/factor_template
AT=$ROOT/third_party/AlphaAgent/alphaagent/scenarios/qlib/experiment/factor_template
FILES="$QT/conf_baseline.yaml $QT/conf_combined_factors.yaml $AT/conf.yaml $AT/conf_cn_combined_kdd_ver.yaml $ROOT/third_party/QuantaAlpha/.env $ROOT/third_party/AlphaAgent/.env"
BENCH='[AAPL, ABT, ADBE, ADP, AEP, AFL, AMGN, AMZN, AXP, BA, BAC, BAX, BDX, BMY, C, CAT, CL, COST, CSCO, CVX, DE, DIS, GE, HD, IBM, INTC, JNJ, JPM, KO, MSFT]'
for f in $FILES; do [ -f $f.cn ] || cp -p $f $f.cn; done
case "$1" in
cn) for f in $FILES; do cp -p $f.cn $f; done ;;
us) for f in $FILES; do cp -p $f.cn $f; done
    sed -i -e 's|provider_uri: ".*cn_data"|provider_uri: "'$ROOT'/data/qlib/us_data"|' -e 's|^\( *\)region: cn|\1region: us|' \
           -e 's|^market: &market csi300|market: \&market sp500|' -e "s|^benchmark: &benchmark SH000300|benchmark: \&benchmark $BENCH|" \
           -e 's|limit_threshold: 0.095|limit_threshold: ~|' $QT/conf_baseline.yaml $QT/conf_combined_factors.yaml $AT/conf.yaml $AT/conf_cn_combined_kdd_ver.yaml
    sed -i -e 's|qlib/cn_data|qlib/us_data|' -e 's|_runs/data_full$|_runs/data_full_us|' -e 's|_runs/data_debug$|_runs/data_debug_us|' \
           $ROOT/third_party/QuantaAlpha/.env $ROOT/third_party/AlphaAgent/.env ;;
*) echo "usage: $0 cn|us"; exit 2 ;;
esac
grep -Hn "provider_uri\|region:\|^market\|^benchmark\|limit_threshold" $QT/conf_baseline.yaml $AT/conf.yaml | grep -v "^.*#" | cut -c90-230
grep -h "qlib\|DATA_FOLDER" $ROOT/third_party/QuantaAlpha/.env $ROOT/third_party/AlphaAgent/.env
