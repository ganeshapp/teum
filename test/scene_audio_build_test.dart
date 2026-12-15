import 'package:flutter_test/flutter_test.dart';
import '../scripts/life/render_scenes.dart';

Map<String, dynamic> unit({bool practice = true}) => {
  'scenes': [
    {
      'id': 'test',
      'items': [
        {
          'id': 'water',
          'ko': '물',
          'phraseKo': '물 주세요.',
          'wordAudioAsset': 'assets/scenes/audio/test-word-water.m4a',
          'phraseAudioAsset': 'assets/scenes/audio/test-phrase-water.m4a',
        },
      ],
      if (practice)
        for (final section in ['warmup', 'sayIt', 'dialogue'])
          section: [
            {
              'id': 'one',
              'ko': '물 주세요.',
              'audioAsset':
                  'assets/scenes/audio/test-${section.toLowerCase()}-one.m4a',
            },
          ],
    },
  ],
};

void main() {
  test(
    'audio builder includes vocabulary and every optional practice section',
    () {
      final clips = collectSceneClips(unit());
      expect(clips.map((clip) => clip.kind), [
        'word',
        'phrase',
        'warmup',
        'sayIt',
        'dialogue',
      ]);
      expect(collectSceneClips(unit(practice: false)), hasLength(2));
      final repeated = clips.where((clip) => clip.text == '물 주세요.').toList();
      expect(repeated.map((clip) => clip.key).toSet(), hasLength(1));
      for (final count in [2, 4, 8]) {
        expect(
          repeated.map((clip) => clip.shardFor(count)).toSet(),
          hasLength(1),
        );
        expect(
          clips.every(
            (clip) => clip.shardFor(count) >= 0 && clip.shardFor(count) < count,
          ),
          isTrue,
        );
      }
    },
  );

  test(
    'audio builder rejects missing models, unsafe paths, and reused output names',
    () {
      for (final change in [
        {'ko': ''},
        {'wordAudioAsset': 'assets/scenes/audio/../../private.m4a'},
        {'phraseAudioAsset': 'assets/scenes/audio/test-word-water.m4a'},
      ]) {
        final data = unit();
        final item = data['scenes'][0]['items'][0] as Map;
        item.addAll(change);
        expect(() => collectSceneClips(data), throwsFormatException);
      }
    },
  );
}
