"""2026-12-25 チョコザップ：390pxで目次がはみ出す（403px）のを直し、お知らせの表を2列にする。1回だけ実行する。"""
import re
p = 'data/article-html/articles__brand__chocozap.html'
t = open(p, encoding='utf-8').read()
a = '<div class="relative"><ol class="grid gap-[8px]">'
assert t.count(a) == 1
t = t.replace(a, '<div class="relative"><ol class="grid gap-[8px]">')
def li(h): return f'<li><a href="#{h}" class="leading-1.6 w-fit text-[12px] tracking-[0.08em] hover:underline md:text-[14px]">{h}</a></li>'
def after(t, text, h):
    k = f'{text}</a></li>'; assert t.count(k) == 1, text
    return t.replace(k, k + li(h) if isinstance(h, str) else k + ''.join(map(li, h)))
t = after(t, '第三者の満足度調査とアプリの評価（件数・出典つき）', 'App Storeの直近の投稿500件の内訳')
t = after(t, '最寄りの店舗の混雑状況', ['入会前に確認したい公式のお知らせ（2026年10月〜12月）', '利用前に確認したいルール'])
i = t.index('min-width:560px"'); j = t.index('</table>', i); s = t[i:j]
s = s.replace('min-width:560px"', '"', 1).replace('<th class="best-fit-table-header">出典</th>', '', 1)
s, n = re.subn(r'</td><td class="best-fit-table-cell">(<a [^>]*>[^<]*のお知らせ</a>)</td></tr>', r'（\1）</td></tr>', s)
assert n == 4
t = t[:i] + s + t[j:]
# 目次のリンクが white-space:nowrap のため、長い見出しだけ折り返しを許可する
for h in ('第三者の満足度調査とアプリの評価（件数・出典つき）', '入会前に確認したい公式のお知らせ（2026年10月〜12月）'):
    k = f'class="leading-1.6 w-fit text-[12px] tracking-[0.08em] hover:underline md:text-[14px]">{h}</a>'
    assert t.count(k) == 1; t = t.replace(k, 'style="white-space:normal" ' + k)
open(p, 'w', encoding='utf-8').write(t)
