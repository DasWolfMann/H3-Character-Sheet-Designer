"""Optional weapon and accessory close-ups, laid out like the hand and foot details."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from h3_character_sheet.compiler import StateValidationError
from h3_character_sheet.guide_13 import render_reference13_guide
from h3_character_sheet.minimax_image_compiler import VIEW_PROMPTS, compile_minimax_image_state
from h3_character_sheet.reference_v13_compiler import compile_reference_v13_state
from h3_character_sheet.state_13 import DEFAULT_STATE, parse_reference13_state
from h3_character_sheet.view_catalog_13 import CORE_VIEW_IDS, GEAR_IDS, PRESETS, VIEW_DETAILS, VIEW_IDS

ROOT = Path(__file__).resolve().parents[1]
ALL_REFS = {f'reference_image_{i}': True for i in range(1, 4)}


def state(views, **extra):
    return json.dumps({**copy.deepcopy(DEFAULT_STATE), 'views': list(views), **extra})


def panels(result):
    return {panel['id']: panel['rect'] for panel in result['layout']['panels']}


class GearViewTests(unittest.TestCase):
    def test_catalog_keeps_all_thirteen_preset_and_appends_gear(self):
        self.assertEqual(GEAR_IDS, ('weapon', 'accessories'))
        self.assertEqual(VIEW_IDS, (*CORE_VIEW_IDS, *GEAR_IDS))
        self.assertEqual(len(PRESETS['detail']), 13)
        self.assertTrue(set(GEAR_IDS).isdisjoint(PRESETS['detail']))
        for view in GEAR_IDS:
            self.assertIn(view, VIEW_DETAILS)
            self.assertIn(view, VIEW_PROMPTS)

    def test_gear_prompts_name_chinese_items(self):
        weapon, accessories = VIEW_DETAILS['weapon'][1], VIEW_DETAILS['accessories'][1]
        for word in ('Chinese-style', 'jian', 'dao', 'war fan', 'not a Japanese katana'):
            self.assertIn(word, weapon)
        for word in ('Chinese-style', 'jade pendant', 'hairpin'):
            self.assertIn(word, accessories)
        self.assertIn('jian', VIEW_PROMPTS['weapon'])
        self.assertIn('Chinese-style', VIEW_PROMPTS['accessories'])

    def test_state_accepts_gear_in_canonical_order(self):
        parsed = parse_reference13_state(state(['accessories', 'weapon', 'body_front']))
        self.assertEqual(parsed['views'], ['body_front', 'weapon', 'accessories'])
        with self.assertRaises(StateValidationError):
            parse_reference13_state(state(['shield']))

    def test_gear_column_sits_right_of_hands_and_feet(self):
        for guide in (False, True):
            with self.subTest(guide=guide):
                result = compile_reference_v13_state(
                    state([*PRESETS['five'], 'hands', 'feet', *GEAR_IDS]), use_layout_image=guide)
                rects = panels(result)
                self.assertEqual(rects['hands'][0], rects['feet'][0])
                self.assertEqual(rects['weapon'][0], rects['accessories'][0])
                self.assertGreater(rects['weapon'][0], rects['hands'][0] + rects['hands'][2])
                self.assertLess(rects['weapon'][1], rects['accessories'][1])
                self.assertEqual(max(x + w for x, _, w, _ in rects.values()), rects['weapon'][0] + rects['weapon'][2])

    def test_gear_alone_still_forms_its_own_column(self):
        result = compile_reference_v13_state(state(GEAR_IDS))
        rects = panels(result)
        self.assertEqual(rects['weapon'][0], rects['accessories'][0])
        self.assertLess(rects['weapon'][1], rects['accessories'][1])

    def test_guide_leaves_gear_frames_blank_and_renders(self):
        result = compile_reference_v13_state(state([*CORE_VIEW_IDS, *GEAR_IDS]), use_layout_image=True)
        guide = {panel['id']: panel for panel in result['guide_geometry']['panels']}
        for view in GEAR_IDS:
            self.assertTrue(guide[view]['blank'])
            self.assertNotIn('source', guide[view])
        image = render_reference13_guide(result['guide_geometry'], result['layout'])
        left, top, right, bottom = guide['weapon']['bounds']
        self.assertEqual(image.crop((left + 5, top + 5, right - 5, bottom - 5)).convert('L').getextrema()[0], 255)

    def test_p_h3_prompt_has_one_record_per_gear_view(self):
        for guide in (False, True):
            with self.subTest(guide=guide):
                result = compile_reference_v13_state(
                    state([*CORE_VIEW_IDS, *GEAR_IDS]), use_layout_image=guide, reference_presence=ALL_REFS)
                prompt = result['prompt']
                self.assertIn('1 weapon detail + 1 accessories detail = 15 selected views', prompt)
                for view in GEAR_IDS:
                    self.assertEqual(prompt.count(f'Panel {view}:'), 1)
                    self.assertIn(VIEW_DETAILS[view][1], prompt)
                self.assertEqual(len(result['view_prompts']), 15)
                self.assertIn('Weapon and accessory details are separate close-ups', prompt)
                # Adding gear leaves the GPU-tuned full 13-view wording alone.
                self.assertNotIn('the detail column at the far right', prompt)

    def test_full_thirteen_views_prompt_is_unchanged_by_gear_support(self):
        result = compile_reference_v13_state(state(CORE_VIEW_IDS), use_layout_image=True)
        self.assertIn('Place the feet and footwear detail in the lower area of the detail column at the far right', result['prompt'])
        self.assertNotIn('weapon', result['prompt'])

    def test_view_prompt_override_and_other_part_reach_gear(self):
        raw = state(['body_front', 'weapon'], view_prompts={'weapon': 'A jade-hilted jian with a red tassel.'},
                    part_prompts={'other': 'Celadon jade accents.'})
        result = compile_reference_v13_state(raw)
        record = next(line for line in result['view_prompts'] if line.startswith('Panel weapon:'))
        self.assertIn('A jade-hilted jian with a red tassel.', record)
        self.assertIn('Celadon jade accents.', result['prompt'])
        self.assertEqual(compile_reference_v13_state(result['state_json'])['prompt'], result['prompt'])

    def test_minimax_single_gear_view_is_a_detail_illustration(self):
        for view in GEAR_IDS:
            with self.subTest(view=view):
                result = compile_minimax_image_state(state([view]))
                self.assertTrue(result['prompt'].startswith('Create a single centered detail illustration from <Picture 1>.'))
                self.assertIn(VIEW_PROMPTS[view], result['prompt'])

    def test_minimax_sheet_lists_gear_column_last(self):
        for guide in (False, True):
            with self.subTest(guide=guide):
                result = compile_minimax_image_state(state([*PRESETS['five'], *GEAR_IDS]), use_layout_image=guide)
                last = [line for line in result['prompt'].splitlines() if VIEW_PROMPTS['weapon'] in line]
                self.assertEqual(len(last), 1)
                self.assertIn(' / ' + VIEW_PROMPTS['accessories'], last[0])
                self.assertEqual(set(result['default_view_prompts']) & set(GEAR_IDS), set(GEAR_IDS))

    def test_minimax_all_fifteen_views_without_guide_lists_every_view(self):
        result = compile_minimax_image_state(state(VIEW_IDS))
        self.assertNotIn('Arrange four blocks side by side', result['prompt'])
        self.assertEqual({record.split(':', 1)[0] for record in result['view_prompts']}, set(VIEW_IDS))

    def test_no_clothing_keeps_gear_views(self):
        result = compile_minimax_image_state(state([*CORE_VIEW_IDS, *GEAR_IDS], clothing_type='none'))
        self.assertEqual([p['id'] for p in result['layout']['panels']][-2:], list(GEAR_IDS))

    @unittest.skipUnless(shutil.which('node'), 'Node.js is optional for Python-only installations')
    def test_js_view_lists_match_python(self):
        script = """
import {VIEW_IDS, GEAR_VIEW_IDS, PRESETS, V13_PRESETS, parseReference13State} from './web/reference13_state.js';
let input = ''; for await (const part of process.stdin) input += part;
console.log(JSON.stringify({views: VIEW_IDS, gear: GEAR_VIEW_IDS, detail: PRESETS.detail, v13detail: V13_PRESETS.detail,
  parsed: parseReference13State(input, Infinity, true).views}));
"""
        result = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT, text=True,
                                input=state(['accessories', 'weapon', 'hands']), capture_output=True, check=True)
        actual = json.loads(result.stdout)
        self.assertEqual(actual['views'], list(VIEW_IDS))
        self.assertEqual(actual['gear'], list(GEAR_IDS))
        self.assertEqual(actual['detail'], list(PRESETS['detail']))
        self.assertEqual(actual['v13detail'], list(PRESETS['detail']))
        self.assertEqual(actual['parsed'], parse_reference13_state(state(['accessories', 'weapon', 'hands']))['views'])


if __name__ == '__main__':
    unittest.main()
