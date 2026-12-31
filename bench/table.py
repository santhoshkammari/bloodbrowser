#!/usr/bin/env python3
"""Fills the table at the top of README.md from bench/results/latest: bench/table.py. docs/releasing.md says how those numbers are made."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
LATEST = HERE / 'bench/results/latest'


def load(name): return json.loads((LATEST / f'{name}.json').read_text())
def found(name, **want): return {r['browser']: r for r in load(name)['results'] if all(r.get(k) == v for k, v in want.items())}


def row(name, runs, value, unit, more_is_better=False):
    ours, chrome = (value(runs[b]) for b in ('hemo', 'chrome'))
    told = [f'{x:,.0f}{unit}' if unit else f'{x:.1f}' for x in (ours, chrome)]
    best = (ours > chrome) != more_is_better
    told[best] = f'**{told[best]}**'
    return f'| {name} | {told[0]} | {told[1]} |'


about = load('start')['about']
start = lambda what: found('start', case='later start', what=what)
search = lambda run, what: found(f'search-{run}/search', what=what)
ms, pss = (lambda r: r['ms']['median']), (lambda r: r['pss']['median'])
lines = [
    f'| | bloodbrowser {about["browsers"]["hemo"]["version"].split()[-1]} | Chrome {about["browsers"]["chrome"]["version"].split()[-1]} |', '|---|--:|--:|',
    row('Open the browser, empty tab ready', start('empty tab'), lambda r: r['drawn']['median'], ' ms'),
    row('Open it with a page', start('page'), lambda r: r['page']['median'], ' ms'),
    row('Open a window again after the last one was closed (3)', found('start', case='opened again', what='empty tab'), lambda r: r['drawn']['median'], ' ms'),
    row('Open a new tab, until nothing moves', found('moments', what='new tab'), lambda r: r['last']['median'], ' ms'),
    row('Switch tabs, the same way', found('moments', what='switch tabs'), lambda r: r['last']['median'], ' ms'),
    row('Go back, the same way', found('moments', what='back'), lambda r: r['last']['median'], ' ms'),
    row('Open a page with 24 photos (7), the same way', found('moments', what='open 24 photos'), lambda r: r['last']['median'], ' ms'),
    row('Memory, one page', found('memory', what='one page'), pss, ' MB'),
    row('Memory of its own, one page (5)', found('memory', what='one page'), lambda r: r['own']['median'], ' MB'),
    row('Memory, a page with 24 photos (7)', found('memory', what='24 photos'), pss, ' MB'),
    row('Memory, 100 tabs', found('tabs'), lambda r: r['awake']['Pss'], ' MB'),
    row('The same 100 tabs, ten minutes later (4)', found('tabs'), lambda r: r['later']['Pss'], ' MB'),
    row('Work while you read, in ms of each second (6)', found('idle'), ms, ''),
    row("Open it with Google's front page (1)", search('off', 'front'), ms, ' ms'),
    row('Google results after Enter (1), words offered as you type (2)', search('on', 'new'), ms, ' ms'),
    row('The same with that turned off', search('off', 'new'), ms, ' ms'),
    row('Speedometer 3.1, scripts and pages, more is better', found('scripts'), lambda r: r['score'], '', True),
    row('Size of the program', about['browsers'], lambda r: r['disk MB'], ' MB'),
    '', f'Measured with version {about["browsers"]["hemo"]["version"].split()[-1]} on {about["when"][:10]} on a cloud computer with Linux, {about["cores"]} cores ({about["cpu"].split("@")[-1].strip()}) and {about["memory MB"] / 1000:.0f} GB. Chrome is Chrome for Testing.',
]
readme = HERE / 'README.md'
before, rest = readme.read_text().split('<!-- numbers -->\n')
readme.write_text(f'{before}<!-- numbers -->\n' + '\n'.join(lines) + '\n<!-- end of numbers -->\n' + rest.split('<!-- end of numbers -->\n')[1])
