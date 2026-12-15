"""Release checks use exact declared assets and recover only their own writes."""
import io
import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import publish
from check_apk import check_runtime_assets, declared_runtime_assets


class ApkAssetsTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / 'pubspec.yaml').write_text('''name: example
flutter:
  assets:
    - assets/data/guided_lessons.json
    - assets/starter/
    - assets/voice/LICENSE
  fonts:
    - family: Example
      fonts:
        - asset: assets/fonts/Example.ttf
          weight: 400
''')
        self.files = {'assets/data/guided_lessons.json': b'{}',
                      'assets/starter/first.m4a': b'audio',
                      'assets/voice/LICENSE': b'license',
                      'assets/fonts/Example.ttf': b'font'}
        for name, content in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        (self.root / 'assets/data/source_plan.json').write_text('not declared')
        (self.root / 'assets/starter/subdir').mkdir()
        (self.root / 'assets/starter/subdir/not_declared.txt').write_text('nested')

    def archive(self, files):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive:
            for name, content in files.items():
                archive.writestr('assets/flutter_assets/' + name, content)
        stream.seek(0)
        return zipfile.ZipFile(stream)

    def test_exact_pubspec_assets_include_fonts_licenses_and_starter(self):
        self.assertEqual(declared_runtime_assets(self.root), set(self.files))
        with self.archive(self.files) as archive:
            self.assertEqual(check_runtime_assets(archive, self.root), set(self.files))

    def test_missing_declared_asset_cannot_be_silently_skipped(self):
        for missing in self.files:
            with self.subTest(missing=missing):
                files = {k: v for k, v in self.files.items() if k != missing}
                with self.archive(files) as archive:
                    with self.assertRaisesRegex(AssertionError, 'Missing runtime asset'):
                        check_runtime_assets(archive, self.root)

    def test_existing_but_stale_runtime_asset_is_rejected(self):
        with self.archive({**self.files, 'assets/fonts/Example.ttf': b'old-font'}) as archive:
            with self.assertRaisesRegex(AssertionError, 'Example.ttf'):
                check_runtime_assets(archive, self.root)


class PublicationResumeTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        self.checkout = root / 'checkout'
        self.work = root / 'work'
        self.checkout.mkdir()
        self.work.mkdir()
        self.outputs = {'life-course-v2.json': b'{"new": true}\n',
                        'life-building-blocks-plan.json': b'{"plan": true}\n',
                        'life-building-blocks-status.json': b'{"complete": true}\n'}
        (self.checkout / 'life-course.json').write_bytes(b'original catalogue')
        self.addCleanup(patch.stopall)
        patch.object(publish, 'CHECKOUT', self.checkout).start()
        patch.object(publish, 'WORK', self.work).start()

    def git_status(self, *, unstaged=(), staged=(), untracked=()):
        results = {('git', 'diff', '--name-only'): '\n'.join(unstaged),
                   ('git', 'diff', '--cached', '--name-only'): '\n'.join(staged),
                   ('git', 'ls-files', '--others', '--exclude-standard'): '\n'.join(untracked)}
        return patch.object(publish, 'run', side_effect=lambda args, **kwargs: results[tuple(args)])

    def test_exact_staged_outputs_resume_without_changing_original_catalogue(self):
        for name, content in self.outputs.items():
            (self.checkout / name).write_bytes(content)
        with self.git_status(staged=self.outputs), patch.object(
                publish.subprocess, 'check_output',
                side_effect=lambda args, **kwargs: self.outputs[args[-1][1:]]):
            publish.validate_publication_checkout(self.outputs)
        publish.write_publication_files(self.outputs)
        self.assertEqual((self.checkout / 'life-course.json').read_bytes(), b'original catalogue')

    def test_unrelated_and_different_output_edits_are_rejected(self):
        with self.git_status(untracked=['unrelated.txt']):
            with self.assertRaisesRegex(AssertionError, 'Unrelated'):
                publish.validate_publication_checkout(self.outputs)
        (self.checkout / 'life-course-v2.json').write_bytes(b'user edit')
        with self.git_status(unstaged=['life-course-v2.json']):
            with self.assertRaisesRegex(AssertionError, 'Unreviewed publication edit'):
                publish.validate_publication_checkout(self.outputs)

    def test_interruption_between_atomic_replacements_can_resume(self):
        replace = Path.replace
        def interrupt_second(path, target):
            if path.name == 'life-building-blocks-plan.json':
                raise OSError('simulated interruption')
            return replace(path, target)
        with patch.object(Path, 'replace', new=interrupt_second):
            with self.assertRaisesRegex(OSError, 'interruption'):
                publish.write_publication_files(self.outputs)
        self.assertEqual((self.checkout / 'life-course-v2.json').read_bytes(), self.outputs['life-course-v2.json'])
        self.assertFalse((self.checkout / 'life-building-blocks-plan.json').exists())
        with self.git_status(untracked=['life-course-v2.json']):
            publish.validate_publication_checkout(self.outputs)
        publish.write_publication_files(self.outputs)
        for name, content in self.outputs.items():
            self.assertEqual((self.checkout / name).read_bytes(), content)
        self.assertEqual((self.checkout / 'life-course.json').read_bytes(), b'original catalogue')


class AnonymousDownloadTest(unittest.TestCase):
    def setUp(self):
        self.body = b'complete public archive' * 100000
        self.pack = {'id': 'bb-01', 'url': 'https://github.com/example/assets/releases/download/v1/bb-01-r1.zip',
                     'sha256': hashlib.sha256(self.body).hexdigest(), 'downloadBytes': len(self.body)}

    def download(self, body=None, code=0, pack=None):
        process = MagicMock()
        process.__enter__.return_value = process
        process.stdout = io.BytesIO(self.body if body is None else body)
        process.wait.return_value = code
        factory = patch.object(publish.subprocess, 'Popen', return_value=process)
        return factory, process, self.pack if pack is None else pack

    def test_https_only_bounded_anonymous_command_uses_system_trust(self):
        factory, process, pack = self.download()
        with factory as popen:
            result = publish.verify_anonymous_download(pack)
        args = popen.call_args.args[0]
        self.assertEqual(args[:2], ['/usr/bin/curl', '--disable'])
        for flag, value in [('--proto', '=https'), ('--proto-redir', '=https'),
                            ('--connect-timeout', '20'), ('--max-time', '180'),
                            ('--max-redirs', '5'), ('--url', pack['url'])]:
            self.assertEqual(args[args.index(flag) + 1], value)
        self.assertIn('--fail', args)
        self.assertIn('--location', args)
        for forbidden in ['-k', '--insecure', '--proxy-insecure', '-H', '--header',
                          '-u', '--user', '--netrc', '--netrc-optional', '--cacert']:
            self.assertNotIn(forbidden, args)
        self.assertNotIn('shell', popen.call_args.kwargs)
        self.assertEqual(result, {'sha256': pack['sha256'], 'downloadBytes': len(self.body)})
        process.wait.assert_called_once()

    def test_nonzero_curl_exit_rejects_even_a_complete_matching_body(self):
        factory, _, pack = self.download(code=60)
        with factory, self.assertRaisesRegex(RuntimeError, 'curl exit 60'):
            publish.verify_anonymous_download(pack)

    def test_size_and_checksum_mismatches_are_rejected(self):
        for body, message in [(self.body[:-1], 'size mismatch'),
                              (b'x' + self.body[1:], 'checksum mismatch')]:
            factory, _, pack = self.download(body=body)
            with factory, self.assertRaisesRegex(AssertionError, message):
                publish.verify_anonymous_download(pack)

    def test_http_and_url_credentials_are_rejected_before_spawning(self):
        for url in ['http://github.com/archive.zip', 'https://user:secret@github.com/archive.zip']:
            with patch.object(publish.subprocess, 'Popen') as popen:
                with self.assertRaisesRegex(AssertionError, 'credential-free HTTPS'):
                    publish.verify_anonymous_download({**self.pack, 'url': url})
                popen.assert_not_called()


if __name__ == '__main__':
    unittest.main()
