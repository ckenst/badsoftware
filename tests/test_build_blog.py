import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import build_blog


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


EXPECTED_NAVIGATION = (
    ('/testopsy.html', 'TestOpsy'),
    ('/advisory.html', 'Advisory'),
    ('/implementation.html', 'Implementation'),
    ('/case-studies/index.html', 'Case Studies'),
    ('/blog/index.html', 'Insights'),
    ('/about.html', 'About'),
    ('/contact.html', 'Discuss a TestOpsy'),
)


class SiteBuildTests(unittest.TestCase):
    def test_build_refreshes_homepage_with_two_newest_posts(self):
        original_homepage = (REPOSITORY_ROOT / 'docs/index.html').read_text()
        with tempfile.TemporaryDirectory() as temp_directory:
            workspace = Path(temp_directory)
            shutil.copytree(REPOSITORY_ROOT / 'posts', workspace / 'posts')
            shutil.copytree(REPOSITORY_ROOT / 'case-studies', workspace / 'case-studies')
            (workspace / 'docs').mkdir()
            homepage_path = workspace / 'docs/index.html'
            homepage_path.write_text(original_homepage)
            newest_post = workspace / 'posts/a-newer-post.txt'
            newest_post.write_text(
                'title: A newer <post> & update\n'
                'date: 2026-12-12\n'
                'slug: a-newer-post\n'
                'excerpt: More <details> & examples.\n'
                '---\nA new post.\n'
            )

            previous_directory = Path.cwd()
            try:
                os.chdir(workspace)
                build_blog.main()
                homepage = homepage_path.read_text()
                self.assertEqual(
                    re.findall(r'class="news-card" href="([^"]+)"', homepage),
                    [
                        '/blog/a-newer-post.html',
                        '/blog/knowing-how-things-work-still-matters.html',
                    ],
                )
                self.assertIn('<h4>A newer &lt;post&gt; &amp; update</h4>', homepage)
                self.assertIn('<p>More &lt;details&gt; &amp; examples.</p>', homepage)
                self.assertIn('December 12, 2026', homepage)

                newest_post.unlink()
                build_blog.main()
                refreshed_homepage = homepage_path.read_text()
                self.assertEqual(
                    re.findall(r'class="news-card" href="([^"]+)"', refreshed_homepage),
                    [
                        '/blog/knowing-how-things-work-still-matters.html',
                        '/blog/conversation-driven-development.html',
                    ],
                )

                for post_file in (workspace / 'posts').glob('*.txt'):
                    if post_file.name != 'template.txt':
                        post_file.unlink()
                build_blog.main()
                empty_homepage = homepage_path.read_text()
                self.assertNotIn('class="news-card"', empty_homepage)
            finally:
                os.chdir(previous_directory)

            for html in (homepage, refreshed_homepage, empty_homepage):
                with self.subTest(homepage=html[:40]):
                    without_cards = lambda text: re.sub(
                        r'(<div class="news-grid">).*?(</div>)',
                        r'\1\2', text, flags=re.DOTALL,
                    )
                    self.assertEqual(without_cards(html), without_cards(original_homepage))

    def test_post_renders_links_without_exposing_raw_html_or_unsafe_urls(self):
        body = (
            'Read [the tooling update](https://example.com/update?first=1&second=2). '
            '<script>alert("unsafe")</script> '
            '[unsafe](javascript:alert(1))'
        )

        html = build_blog.generate_html({'title': 'Link example'}, body, 'link-example')

        self.assertIn(
            '<a href="https://example.com/update?first=1&amp;second=2" '
            'target="_blank" rel="noopener">the tooling update</a>',
            html,
        )
        self.assertIn('&lt;script&gt;alert("unsafe")&lt;/script&gt;', html)
        self.assertNotIn('<script>alert("unsafe")</script>', html)
        self.assertNotIn('href="javascript:', html)
        self.assertNotIn('&amp;amp;', html)

    def test_post_markdown_mirrors_preserve_links_and_escape_raw_html(self):
        link = '[the tooling update](https://example.com/update?first=1&second=2)'
        post = {
            'title': 'Link example',
            'date': '2026-12-11',
            'slug': 'link-example',
            'excerpt': 'A post with a link.',
            'tags': [],
            'body': f'Read {link}.\n\n<script>unsafe</script>',
        }

        for markdown in (
            build_blog.generate_post_markdown(post),
            build_blog.generate_llms_full_txt([post], []),
        ):
            with self.subTest(markdown=markdown[:80]):
                self.assertIn(link, markdown)
                self.assertIn(r'\<script\>unsafe\</script\>', markdown)

    def assert_has_primary_navigation(self, html):
        for href, label in EXPECTED_NAVIGATION:
            with self.subTest(href=href):
                self.assertRegex(
                    html,
                    rf'href="{re.escape(href)}"[^>]*>{re.escape(label)}</a>',
                )

        self.assertNotIn('href="/services.html">Services</a>', html)
        self.assertNotIn('href="/blog/index.html">Blog</a>', html)
        self.assertNotIn('href="/contact.html">Contact Us</a>', html)

    def test_build_generates_case_studies_and_insights_with_new_navigation(self):
        with tempfile.TemporaryDirectory() as temp_directory:
            workspace = Path(temp_directory)
            shutil.copytree(REPOSITORY_ROOT / 'posts', workspace / 'posts')
            shutil.copytree(REPOSITORY_ROOT / 'case-studies', workspace / 'case-studies')
            (workspace / 'docs').mkdir()

            shutil.copyfile(REPOSITORY_ROOT / 'docs/index.html', workspace / 'docs/index.html')

            previous_directory = Path.cwd()
            try:
                os.chdir(workspace)
                build_blog.main()
            finally:
                os.chdir(previous_directory)

            index_html = (workspace / 'docs/case-studies/index.html').read_text()
            detail_html = (
                workspace
                / 'docs/case-studies/mailinator-developer-experience.html'
            ).read_text()
            blog_html = (workspace / 'docs/blog/index.html').read_text()
            sitemap = (workspace / 'docs/sitemap.xml').read_text()

            self.assertIn('Mailinator', index_html)
            self.assertIn(
                '/case-studies/mailinator-developer-experience.html',
                index_html,
            )
            self.assertIn('Project snapshot', detail_html)
            self.assertIn('Ruby', detail_html)
            self.assertIn('64.5%', detail_html)
            self.assertIn('Release status as of November 12, 2026', detail_html)
            self.assertIn('Follow-up measurement', detail_html)
            self.assertIn('1.1.2', detail_html)
            self.assertIn('1.0.9', detail_html)
            self.assertIn('2.0.0', detail_html)
            self.assertIn('65.9%', detail_html)
            self.assertIn('5,576 downloads', detail_html)
            self.assertNotIn(
                "The C# release showed an early increase but had not been available long enough",
                detail_html,
            )
            self.assertIn('<title>Insights — The Bad Software Company</title>', blog_html)
            self.assertIn('<h2>Insights</h2>', blog_html)
            self.assertIn('Articles, research, talks, and company news', blog_html)
            self.assert_has_primary_navigation(blog_html)
            self.assert_has_primary_navigation(detail_html)
            for page in ('testopsy', 'advisory', 'implementation'):
                self.assertTrue((workspace / f'docs/{page}.html.md').exists())
                self.assertIn(
                    f'https://badsoftware.com/{page}.html',
                    sitemap,
                )

    def test_static_pages_use_new_primary_navigation(self):
        for relative_path in (
            'docs/index.html',
            'docs/about.html',
            'docs/services.html',
            'docs/testopsy.html',
            'docs/advisory.html',
            'docs/implementation.html',
            'docs/contact.html',
        ):
            with self.subTest(path=relative_path):
                html = (REPOSITORY_ROOT / relative_path).read_text()
                self.assert_has_primary_navigation(html)

    def test_homepage_connects_assessment_to_implementation(self):
        html = (REPOSITORY_ROOT / 'docs/index.html').read_text()

        self.assertIn('Start with a TestOpsy', html)
        self.assertIn('Each service stands on its own', html)
        self.assertIn('href="/testopsy.html"', html)
        self.assertIn('href="/advisory.html"', html)
        self.assertIn('href="/implementation.html"', html)
        self.assertIn(
            'href="/case-studies/mailinator-developer-experience.html"',
            html,
        )

    def test_testopsy_page_explains_what_happens_after_the_assessment(self):
        html = (REPOSITORY_ROOT / 'docs/testopsy.html').read_text()

        self.assertIn('What happens after a TestOpsy?', html)
        self.assertIn('href="/advisory.html"', html)
        self.assertIn('href="/implementation.html"', html)

    def test_contact_page_offers_the_fit_call_from_issue_18(self):
        html = (REPOSITORY_ROOT / 'docs/contact.html').read_text()

        self.assertIn('<h2>Discuss a TestOpsy</h2>', html)
        self.assertIn('Request a free 30-minute fit call', html)
        self.assertIn('whether a TestOpsy is appropriate', html)
        self.assertNotIn('Book a free 30-minute fit call', html)

    def test_implementation_is_available_as_a_standalone_service(self):
        html = (REPOSITORY_ROOT / 'docs/implementation.html').read_text()

        self.assertIn('Implementation is a standalone service', html)


if __name__ == '__main__':
    unittest.main()
