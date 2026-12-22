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

    def test_no_editorial_queue_builds_source_pages_only(self):
        articles, locations = load_articles(ROOT)
        self.assertEqual(articles, [])
        self.assertEqual(locations, {})
        names = build(ROOT, self.output, datetime.fromisoformat('2026-12-19T14:17:00+00:00'))
        self.assertEqual(names, [])
        self.assertFalse((self.output / '_editorial').exists())
        pages = sorted(self.output.glob('*.html'))
        self.assertEqual(len(pages), 313)
        urls = [x.text for x in ET.parse(self.output/'sitemap.xml').findall('{*}url/{*}loc')]
        self.assertEqual(len(urls), 312)
        self.assertEqual(len(urls), len(set(urls)))

    def test_no_generated_slugs_in_build(self):
        build(ROOT, self.output, datetime.fromisoformat('2026-12-19T14:17:00+00:00'))
        for slug in ('cleveland-website-redesign-url-inventory.html',
                     'chattanooga-scheduling-holiday-business-hours.html'):
            self.assertFalse((self.output / slug).exists())
            self.assertNotIn(slug, (self.output / 'insights.html').read_text())
            self.assertNotIn(slug, (self.output / 'sitemap.xml').read_text())


if __name__ == '__main__':
    main()
