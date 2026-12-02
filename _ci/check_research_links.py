"""Check external references in the rendered magnesium workbench and guides."""
import json
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get('href', '')
        if tag == 'a' and href.startswith('https://'):
            self.urls.add(href.split('#')[0])


def check(url):
    try:
        req = Request(url, headers={'User-Agent': 'Hahn-Twirl project reference check/1.0'})
        with urlopen(req, timeout=15) as response:
            if not response.read(64):
                return 'broken', url
        return 'reachable', url
    except HTTPError as exc:
        if exc.code in (404, 410):
            return 'broken', url
        # A registered DOI and a readable publisher page are different checks.
        if urlsplit(url).hostname == 'doi.org':
            doi = urlsplit(url).path[1:]
            try:
                with urlopen('https://api.crossref.org/works/' + doi, timeout=15) as response:
                    record = json.load(response)['message']
                if record['DOI'].lower() == doi.lower() and record.get('title'):
                    return f'DOI registered; landing page unverified (HTTP {exc.code})', url
                return 'broken', url
            except HTTPError as registry_error:
                if registry_error.code in (404, 410):
                    return 'broken', url
            except (TimeoutError, URLError, OSError):
                pass
        return f'unverified (HTTP {exc.code})', url
    except (TimeoutError, URLError, OSError) as exc:
        return f'unverified ({exc})', url


def check_research_links(site):
    links = Links()
    for path in ('research/index.html', 'mg25-calibration.html', 'mg25-scattering-benchmark.html'):
        links.feed((Path(site) / path).read_text(encoding='utf8'))
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, sorted(links.urls)))
    for status, url in results:
        print(f'{status}: {url}', flush=True)
    broken = [url for status, url in results if status == 'broken']
    if broken:
        raise ValueError('Broken research references: ' + ', '.join(broken))


if __name__ == '__main__':
    import sys
    check_research_links(sys.argv[1])
