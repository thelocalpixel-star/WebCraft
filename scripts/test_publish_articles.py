from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest import TestCase, main
import xml.etree.ElementTree as ET

from publish_articles import build, load_articles, render_copy, FIRST_DAY, RELEASE_DAYS, ROOT


class PublishingTest(TestCase):
    def test_internal_link_token_renders_and_escapes(self):
        rendered = render_copy('See our [web design Cleveland, TN](/web-design-cleveland-tn.html) page.')
        self.assertIn('<a href="/web-design-cleveland-tn.html">web design Cleveland, TN</a>', rendered)
        self.assertIn('See our', rendered)
        escaped = render_copy('A <script> tag and [not a link](https://example.com/x) stay literal.')
        self.assertIn('&lt;script&gt;', escaped)
        self.assertNotIn('<a href="https://example.com', escaped)
        self.assertIn('[not a link](https://example.com/x)', escaped)

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / 'site'

    def test_daily_boundary_and_link_visibility(self):
        before = datetime.fromisoformat('2026-11-23T14:16:59+00:00')
        self.assertEqual(build(ROOT, self.output, before), [])
        self.assertFalse((self.output / 'cleveland-website-redesign-url-inventory.html').exists())
        self.assertFalse((self.output / '_editorial').exists())
        self.output = Path(self.temp.name) / 'site-after'
        after = datetime.fromisoformat('2026-11-23T14:17:00+00:00')
        names = build(ROOT, self.output, after)
        self.assertEqual(len(names), 32)
        self.assertIn('cleveland-website-redesign-url-inventory.html', names)
        for file in ['insights.html', 'sitemap.xml', 'web-design-cleveland-tn.html', 'web-design.html']:
            self.assertIn(names[0], (self.output / file).read_text())
        self.assertTrue((self.output / 'chattanooga-scheduling-holiday-business-hours.html').exists())

    def test_service_guides_keep_curated_links_ahead_of_recent_articles(self):
        names = build(ROOT, self.output, datetime.fromisoformat('2026-11-23T14:17:00+00:00'))
        page = (self.output / 'web-design.html').read_text()
        guides = re.search(r'<section class="wrap section helpful-guides".*?</section>', page, re.S)
        self.assertIsNotNone(guides)
        content = guides.group()
        archive = content.index('<details class="helpful-guides-archive">')
        self.assertIn('/website-cost-east-tennessee.html', content[:archive])
        self.assertIn('/' + names[0], content[archive:])
        self.assertNotIn('/' + names[0], content[:archive])

    def test_all_thirty_days_have_the_full_location_roster(self):
        articles, locations = load_articles(ROOT)
        self.assertEqual(len(articles), 960)
        self.assertEqual(len(locations), 32)
        actual = Counter(article.publish_at.date() for article in articles)
        expected = {FIRST_DAY + timedelta(days=offset): 32 for offset in range(RELEASE_DAYS)}
        self.assertEqual(actual, expected)

    def test_full_schedule_preserves_article_design_and_canonical_urls(self):
        end = datetime.fromisoformat('2026-12-22T14:17:00+00:00')
        names = build(ROOT, self.output, end)
        self.assertEqual(len(names), 960)
        self.assertEqual(len(set(names)), len(names))
        urls = [x.text for x in ET.parse(self.output/'sitemap.xml').findall('{*}url/{*}loc')]
        self.assertEqual(len(urls), len(set(urls)))
        original = ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')
        self.assertEqual(len(urls), len(original) + len(names))
        insights = (self.output/'insights.html').read_text()
        reference = (ROOT/'cleveland-website-cost.html').read_text()
        shared_design = [
            re.search(pattern, reference, re.S).group()
            for pattern in (
                r'<link\b[^>]*href="/studio\.css(?:\?[^"]*)?"[^>]*>',
                r'<header class="wrap nav">.*?</header>',
                r'<footer class="wrap">.*?</footer>',
            )
        ]
        self.assertEqual((self.output/'studio.css').read_bytes(), (ROOT/'studio.css').read_bytes())
        for name in names:
            with self.subTest(article=name):
                page = (self.output/name).read_text()
                self.assertIn('/'+name, insights)
                self.assertIn('https://localwebcraft.com/'+name, urls)
                for fragment in shared_design:
                    self.assertIn(fragment, page)
                self.assertIn('<body class="studio-layout studio-article">', page)
                self.assertRegex(page, r'<article class="wrap article">\s*<header>')


if __name__ == '__main__':
    main()
