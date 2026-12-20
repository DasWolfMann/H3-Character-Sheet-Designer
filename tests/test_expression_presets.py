"""Cultivator expression preset: Python helpers, compiled prompts and JS parity."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from h3_character_sheet.expression_sheet import apply_expression_preset, expression_preset_of
from h3_character_sheet.minimax_image_compiler import compile_minimax_image_state
from h3_character_sheet.reference_v13_compiler import compile_reference_v13_state
from h3_character_sheet.state_13 import DEFAULT_STATE
from h3_character_sheet.view_catalog_13 import EXPRESSION_DESCRIPTIONS, EXPRESSION_PRESETS

ROOT = Path(__file__).resolve().parents[1]
POSITIONS = ['upper-left', 'upper-center', 'upper-right', 'lower-left', 'lower-center', 'lower-right']


class ExpressionPresetTests(unittest.TestCase):
    def test_cultivator_fills_every_slot_and_keeps_other_view_prompts(self):
        self.assertEqual(list(EXPRESSION_PRESETS['cultivator']), list(EXPRESSION_DESCRIPTIONS))
        state = {**DEFAULT_STATE, 'expression_sheet': True,
                 'view_prompts': {'face_front': 'Keep this.', 'expression_joy': 'Old smile.'}}
        applied = apply_expression_preset(state, 'cultivator')
        self.assertEqual(applied['view_prompts'], {'face_front': 'Keep this.', **EXPRESSION_PRESETS['cultivator']})
        self.assertEqual(state['view_prompts']['expression_joy'], 'Old smile.')
        self.assertEqual(expression_preset_of(applied), 'cultivator')
        self.assertEqual(expression_preset_of(state), 'custom')
        standard = apply_expression_preset(applied, 'standard')
        self.assertEqual(standard['view_prompts'], {'face_front': 'Keep this.'})
        self.assertEqual(expression_preset_of(standard), 'standard')
        self.assertNotIn('view_prompts', apply_expression_preset(DEFAULT_STATE, 'standard'))
        with self.assertRaises(ValueError):
            apply_expression_preset(state, 'unknown')

    def test_cultivator_prompts_reach_both_designers_in_slot_order(self):
        state = apply_expression_preset({**DEFAULT_STATE, 'expression_sheet': True}, 'cultivator')
        texts = list(EXPRESSION_PRESETS['cultivator'].values())
        for compile_state in (compile_minimax_image_state, compile_reference_v13_state):
            with self.subTest(compiler=compile_state.__name__):
                result = compile_state(json.dumps(state))
                self.assertEqual(result['view_prompts'], [f'The {pos} portrait. {text}' for pos, text in zip(POSITIONS, texts)])
                self.assertIn('killing intent', result['prompt'])
                self.assertNotIn('a joyful smile expression', result['prompt'])
                self.assertEqual(json.loads(result['state_json'])['view_prompts'], EXPRESSION_PRESETS['cultivator'])

    @unittest.skipUnless(shutil.which('node'), 'Node.js is optional for Python-only installations')
    def test_presets_match_javascript(self):
        script = """
import {EXPRESSION_PRESETS, expressionPresetOf} from './web/reference13_state.js';
const cultivator = {view_prompts: {face_front: 'x', ...EXPRESSION_PRESETS.cultivator}};
console.log(JSON.stringify({presets: EXPRESSION_PRESETS, kinds: [expressionPresetOf({}), expressionPresetOf(cultivator),
  expressionPresetOf({view_prompts: {expression_joy: 'y'}})]}));
"""
        result = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT,
                                capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        self.assertEqual(data['presets'], EXPRESSION_PRESETS)
        self.assertEqual(data['kinds'], ['standard', 'cultivator', 'custom'])


if __name__ == '__main__':
    unittest.main()
