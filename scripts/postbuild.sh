#!/bin/bash
# CF Pagesの20,000ファイル上限対策: RSCプリフェッチ用.txtを除去(クライアント遷移はフルロードにフォールバック=静的サイトでは実害なし)
# robots.txt等の正規txtは保護
find out -name "*.txt" ! -name "robots.txt" -type f -delete
echo "pruned: $(find out -type f | wc -l) files remain"

# 店舗詳細を全件非公開にしたときの仮ページ(app/gyms/[brand]/[store] generateStaticParams)を消す
rm -rf out/gyms/_hidden out/gyms/_hidden.html
