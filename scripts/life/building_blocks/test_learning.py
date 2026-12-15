"""Regression tests for the pedagogical promises, independent of audio synthesis."""
import copy
import json
import unittest
from pathlib import Path

from audit import PLAN, audit_plan
from common import CourseError
from practice import lesson_practice


class LearningContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # First two lessons are enough to exercise a real cross-lesson boundary.
        plan = json.loads(PLAN.read_text())
        cls.full_plan = plan
        cls.plan = {**plan, 'lessons': plan['lessons'][:2]}

    def test_actual_course_teaches_then_withholds_new_combinations(self):
        result = audit_plan(self.plan, complete=False)
        self.assertEqual(result['withheldVerbCombinations'], 4)
        self.assertEqual(result['reasoningQuestions'], 18)

    def test_full_course_practice_bases_are_taught_and_answers_stay_covered(self):
        for lesson in self.full_plan['lessons']:
            self.assertEqual(len(lesson_practice(lesson)['exercises']), 4)

    def test_rejects_an_answer_hidden_in_the_opening_dialogue(self):
        plan = copy.deepcopy(self.plan)
        lesson = plan['lessons'][0]
        event = next(e for e in lesson['events'] if e['language'] == 'ko')
        event['text'] = lesson['transferChecks'][0]['targetForm']
        with self.assertRaisesRegex(AssertionError, 'answer exposed before attempt'):
            audit_plan(plan, complete=False)

    def test_rejects_relabeling_an_old_combination_as_new(self):
        plan = copy.deepcopy(self.plan)
        event = next(e for e in plan['lessons'][0]['events'] if e['language'] == 'ko')
        event['text'] = plan['lessons'][1]['transferChecks'][0]['targetForm']
        with self.assertRaisesRegex(AssertionError, 'already heard in an earlier lesson'):
            audit_plan(plan, complete=False)

    def test_rejects_korean_in_english_narration(self):
        plan = copy.deepcopy(self.plan)
        plan['lessons'][0]['events'][0]['text'] += ' 먹어요'
        with self.assertRaisesRegex(CourseError, 'Korean voice'):
            audit_plan(plan, complete=False)

    def test_practice_requires_a_model_of_the_same_pattern(self):
        lesson = copy.deepcopy(self.plan['lessons'][0])
        lesson['transferChecks'][0]['patternId'] = 'an-untaught-pattern'
        with self.assertRaisesRegex(AssertionError, 'needs a taught base model'):
            lesson_practice(lesson)

    def test_supplied_joining_cues_survive_standalone_practice(self):
        lesson = self.full_plan['lessons'][11]
        verb = next(v for v in lesson['sourceUnit']['verbs'] if v['id'] == 'help')
        exercise = next(e for e in lesson_practice(lesson)['exercises']
                        if e.get('verbRefId') == 'v-help')
        self.assertIn(verb['note'], exercise['prompt'])
        self.assertIn('도우', exercise['prompt'])
        self.assertNotIn('도울 수 있어요', exercise['prompt'])

    def test_rejects_answer_in_a_supplied_note_or_hint(self):
        for field in ('note', 'coaching'):
            lesson = copy.deepcopy(self.full_plan['lessons'][11])
            check = lesson['transferChecks'][0]
            unit = lesson['sourceUnit']
            if field == 'note':
                target = next(v for v in unit['verbs'] if 'v-' + v['id'] == check['verbRefId'])
            else:
                target = unit['transfers'][0]
            target[field] += ' ' + check['targetForm']
            with self.assertRaisesRegex(AssertionError, 'answer exposed before reveal'):
                lesson_practice(lesson)


if __name__ == '__main__':
    unittest.main()
