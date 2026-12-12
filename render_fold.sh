#!/bin/zsh
# 三つ折りを書き出し、PDF・確認用の PNG・見え方のページを作る
cd "${0:A:h}"
python3 build_fold.py >/dev/null || exit 1
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for k in outside inside; do
  "$C" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=$PWD/fold-$k.pdf "file://$PWD/fold-$k.html" 2>/dev/null
  # 余白なしの画像(見え方のページで切り抜く)
  "$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --window-size=1123,794 --virtual-time-budget=8000 --screenshot=$PWD/$k.png "file://$PWD/fold-$k.html?raw" 2>/dev/null
  # 折り目つきの画像
  "$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1.4 --window-size=1200,870 --virtual-time-budget=8000 --screenshot=$PWD/fold-$k.png "file://$PWD/fold-$k.html" 2>/dev/null
done
# 印刷所に出す版(塗り足しとトンボ付き)
for k in outside inside; do
  "$C" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=$PWD/fold-$k-print.pdf "file://$PWD/fold-$k-print.html" 2>/dev/null
  "$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1.4 --window-size=1221,892 --virtual-time-budget=8000 --screenshot=$PWD/fold-$k-print.png "file://$PWD/fold-$k-print.html" 2>/dev/null
done
"$C" --headless=new --disable-gpu --hide-scrollbars --window-size=1400,2900 --virtual-time-budget=6000 --screenshot=$PWD/fold-preview.png "file://$PWD/fold-preview.html" 2>/dev/null
python3 -c "import re
for k in ('outside','inside','outside-print','inside-print'): print(k,'pages:',len(re.findall(rb'/Type\s*/Page[^s]',open(f'fold-{k}.pdf','rb').read())))"
