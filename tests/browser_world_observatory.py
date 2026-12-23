"""Optional offline browser checks; requires Playwright and Chromium.

Run: python tests/browser_world_observatory.py --chromium /usr/bin/chromium --out NEW_DIR
"""
import argparse
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('observer_browser', ROOT/'worldfit'/'observatory.py')
observer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observer)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium', required=True)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    from playwright.sync_api import sync_playwright
    raw = json.dumps({'version': 'browser-fixture', 'tick': 9223372036854775807,
                      'persons': {'p0': {'uid': 'p0', 'name': 'Alice',
                                         'private': '</script><img src=x onerror=alert(1)>',
                                         'projects': [{'target': 'p0'}]}}}, ensure_ascii=False).encode()
    target = args.out/'fixture.html'
    target.write_text(observer.render_html(raw), encoding='utf-8')
    receipts = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium, headless=True,
                                     args=['--no-sandbox'])
        for label, viewport in [('desktop', {'width': 1200, 'height': 850}),
                                ('mobile', {'width': 390, 'height': 844})]:
            context = browser.new_context(viewport=viewport, accept_downloads=True)
            page = context.new_page()
            errors, external, dialogs = [], [], []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('request', lambda request: external.append(request.url)
                    if request.url.startswith(('http://', 'https://')) else None)
            page.on('dialog', lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
            # The managed browser blocks file:// navigation. Render our own generated
            # HTML in memory; no browser policy or access control is changed.
            page.set_content(target.read_text(encoding='utf-8'), wait_until='load')
            assert page.locator('h1').inner_text() == "Observatoire d'état — vue auteur"
            page.locator('#pointer').fill('/tick')
            page.locator('#go').click()
            assert page.locator('#value').inner_text() == '9223372036854775807'
            page.locator('#search').fill('Alice')
            assert page.locator('#search-count').inner_text().startswith('1 correspondances')
            page.locator('#results button').first.click()
            assert page.locator('#pointer').input_value() == '/persons/p0/name'
            page.locator('#pointer').fill('/persons/p0/uid')
            page.locator('#go').click()
            page.locator('#references').click()
            assert page.locator('#search-count').inner_text().startswith('2 correspondances')
            with page.expect_download() as downloading:
                page.locator('#download').click()
            output = args.out/(label+'-download.json')
            downloading.value.save_as(output)
            assert output.read_bytes() == raw
            page.screenshot(path=str(args.out/(label+'.png')), full_page=True)
            assert not errors, errors
            assert not external, external
            assert not dialogs, dialogs
            receipts.append({'viewport': label, 'large_integer': 'EXACT_TEXT',
                             'search': 'PASS', 'pointer': 'PASS', 'lexical_references': 'PASS',
                             'source_download': 'BYTE_IDENTICAL', 'js_errors': errors,
                             'external_requests': external, 'dialogs': dialogs})
            context.close()
        version = browser.version
        browser.close()
    (args.out/'receipt.json').write_text(json.dumps({'chromium': version, 'transport': 'set_content_owned_html',
                                                        'file_navigation': 'NOT_VALIDATED_ENVIRONMENT_BLOCK',
                                                        'checks': receipts}, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'chromium': version, 'viewports': len(receipts)}))


if __name__ == '__main__':
    main()
