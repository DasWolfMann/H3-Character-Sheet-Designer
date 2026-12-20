"""Wuxia / Xianxia outfit presets reach both prompt compilers."""
import json
import unittest

from h3_character_sheet.minimax_image_compiler import SETTINGS as IMAGE_SETTINGS, compile_minimax_image_state
from h3_character_sheet.on_compiler_13 import compile_reference13_state
from h3_character_sheet.state_13 import DEFAULT_STATE, SETTINGS
from h3_character_sheet.view_catalog_13 import PRESETS, VIEW_IDS

WUXIA = {
    'hanfu_robe': ('Traditional Chinese Hanfu robe', 'traditional Chinese Hanfu robe, not a Japanese kimono'),
    'sect_uniform': ('Chinese Xianxia sect uniform', 'Chinese Xianxia cultivation-sect uniform'),
    'wide_sleeves': ('Chinese Hanfu robe with wide', 'Chinese Hanfu robe with wide'),
    'martial_robe': ('Chinese Wuxia martial outfit', 'Chinese Wuxia martial-artist outfit'),
}


class WuxiaOutfitTests(unittest.TestCase):
    def test_every_clothing_type_has_prompt_text(self):
        for value in SETTINGS['clothing_type'][1:]:
            self.assertIn(('clothing_type', value), IMAGE_SETTINGS)
        self.assertTrue(set(WUXIA).issubset(SETTINGS['clothing_type']))

    def test_presets_name_chinese_garments(self):
        for value in WUXIA:
            image_text = IMAGE_SETTINGS[('clothing_type', value)]
            self.assertIn('Chinese', image_text)
            for word in ('kimono', 'hakama', 'obi', 'Japanese'):
                self.assertNotIn(word, image_text)

    def test_presets_reach_image_and_extended_prompts(self):
        for value, (image_text, extended_text) in WUXIA.items():
            for views in (PRESETS['five'], PRESETS['clothing'], VIEW_IDS):
                with self.subTest(value=value, views=views):
                    raw = json.dumps({**DEFAULT_STATE, 'views': list(views), 'clothing_type': value})
                    image = compile_minimax_image_state(raw, use_layout_image=True)
                    self.assertIn(image_text, image['prompt'])
                    self.assertEqual(json.loads(image['state_json'])['clothing_type'], value)
                    extended = compile_reference13_state(raw, use_layout_image=False)
                    self.assertIn(extended_text, extended['prompt'])
                    self.assertNotIn('exactly the referenced garment inventory', extended['prompt'])

    def test_presets_do_not_reach_head_only_sheets(self):
        for value, (image_text, extended_text) in WUXIA.items():
            raw = json.dumps({**DEFAULT_STATE, 'views': list(PRESETS['head']), 'clothing_type': value})
            self.assertNotIn(image_text, compile_minimax_image_state(raw)['prompt'])
            self.assertNotIn(extended_text, compile_reference13_state(raw)['prompt'])


if __name__ == '__main__':
    unittest.main()
