"""Desenha linguagens.svg com as linguagens de todos os meus repositórios e o total de commits."""
import json
import os
import re
import urllib.error
import urllib.request

USER = 'nyousl'
MAX = 6
CORES = {'C#': '#9d5cff', 'Python': '#4b8bd6', 'C++': '#f34b7d', 'C': '#8b93a7', 'Rust': '#dea584', 'JavaScript': '#f1e05a',
         'TypeScript': '#3178c6', 'PowerShell': '#2bbac5', 'HTML': '#e34c26', 'CSS': '#b07cd8', 'Lua': '#5a5af0', 'Java': '#b07219'}


def api(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'linguagens'}
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request('https://api.github.com' + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r), r.headers.get('Link') or ''


def repos():
    page, out = 1, []
    while True:
        data, _ = api(f'/users/{USER}/repos?type=owner&per_page=100&page={page}')
        out += [r['name'] for r in data if not r['fork']]
        if len(data) < 100:
            return out
        page += 1


def commits(repo):
    try:
        data, link = api(f'/repos/{USER}/{repo}/commits?author={USER}&per_page=1')
    except urllib.error.HTTPError as e:
        if e.code == 409:      # repositório vazio
            return 0
        raise
    last = re.search(r'[?&]page=(\d+)>; rel="last"', link)
    return int(last.group(1)) if last else len(data)


def pct(v):
    return ('%.1f' % v).replace('.', ',') + '%'


def main():
    total, n = {}, 0
    names = repos()
    for name in names:
        for lang, size in api(f'/repos/{USER}/{name}/languages')[0].items():
            total[lang] = total.get(lang, 0) + size
        n += commits(name)
    soma = sum(total.values())
    if not soma:
        raise SystemExit('nenhuma linguagem encontrada; deixo a imagem como está')
    top = sorted(total.items(), key=lambda x: -x[1])
    rows = top[:MAX]
    if len(top) > MAX:
        rows = top[:MAX - 1] + [('Outras', sum(v for _, v in top[MAX - 1:]))]
    x, bar, leg = 25.0, '', ''
    for i, (lang, size) in enumerate(rows):
        p, c = 100.0 * size / soma, CORES.get(lang, '#565f89')
        w = 445.0 * size / soma
        bar += f'<rect x="{x:.1f}" y="55" width="{w:.1f}" height="10" fill="{c}"/>'
        x += w
        cx, cy = 31 + i % 3 * 150, 90 + i // 3 * 24
        leg += f'<circle cx="{cx}" cy="{cy}" r="5" fill="{c}"/><text x="{cx + 12}" y="{cy + 4}" class="t">{lang} {pct(p)}</text>'
    h = 136 + (len(rows) - 1) // 3 * 24
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="495" height="{h}" viewBox="0 0 495 {h}" role="img" aria-label="Linguagens que eu mais uso">
<style>.h{{font:600 18px 'Segoe UI',Ubuntu,sans-serif;fill:#70a5fd}}.t{{font:400 13px 'Segoe UI',Ubuntu,sans-serif;fill:#c0caf5}}.s{{font:400 12px 'Segoe UI',Ubuntu,sans-serif;fill:#7f88b2}}</style>
<rect width="495" height="{h}" rx="5" fill="#1a1b27"/><text x="25" y="36" class="h">Linguagens que eu mais uso</text>
<clipPath id="b"><rect x="25" y="55" width="445" height="10" rx="5"/></clipPath><g clip-path="url(#b)">{bar}</g>{leg}
<text x="25" y="{h - 14}" class="s">{n} commits em {len(names)} repositórios públicos</text></svg>
'''
    with open('linguagens.svg', 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(rows, n, names)


main()
