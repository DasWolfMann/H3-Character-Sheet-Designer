"""H3 view order and camera conventions; no image or model dependencies."""
from .compiler import BODY_IDS, PRESETS as LEGACY_PRESETS, VIEW_IDS as LEGACY_VIEW_IDS

PORTRAIT_IDS = ('face_front', 'face_left', 'face_right', 'face_3q_left', 'face_3q_right', 'face_back')
CLOTHING_IDS = ('clothing_front', 'clothing_back')
# The original 13 views. Presets and the GPU-tuned "All · 13 views" layouts use only these.
CORE_VIEW_IDS = (*PORTRAIT_IDS, *BODY_IDS, *CLOTHING_IDS, 'hands', 'feet')
# Optional prop close-ups (e.g. Wuxia weapons and jade ornaments), laid out like hands and feet.
GEAR_IDS = ('weapon', 'accessories')
VIEW_IDS = (*CORE_VIEW_IDS, *GEAR_IDS)
# Keep the stored slot IDs so existing custom prompts still open.
EXPRESSION_CONTENT_ALIASES = {'expression_sadness': 'sobbing', 'expression_confusion': 'fear and trembling'}
EXPRESSION_DESCRIPTIONS = {
    'expression_neutral': 'a calm, neutral expression',
    'expression_joy': 'a joyful smile expression',
    'expression_surprise': 'a surprised expression',
    'expression_anger': 'a fierce, angry glare expression',
    'expression_sadness': 'a sad, sobbing expression',
    'expression_confusion': 'a frightened, trembling expression',
}
# Named sets of expression prompts. A preset only fills the per-slot view_prompts
# overrides, so saved JSON stays readable by builds that do not know the preset.
# Mirrored in web/reference13_state.js; keep the text identical.
EXPRESSION_PRESETS = {
    'cultivator': {
        'expression_neutral': 'Show the serene stillness of a Chinese Daoist cultivator in deep meditation: eyes half-closed, relaxed brow, steady breathing as qi circulates.',
        'expression_joy': 'Show the faint, knowing smile of a composed Chinese xianxia immortal: calm eyes, one corner of the mouth slightly raised.',
        'expression_surprise': 'Show the sudden enlightenment of a Chinese cultivator at the moment of breakthrough: eyes wide and bright, lips parted, as if grasping a profound insight.',
        'expression_anger': 'Show the cold killing intent of a Chinese wuxia swordsman: a piercing, unblinking stare, brows drawn low, jaw set, the face otherwise still and icy.',
        'expression_sadness': "Show a Chinese cultivator's qi-surging defiance: teeth gritted, brows furrowed, eyes blazing with resolve, a thin trace of blood at one corner of the mouth, refusing to yield.",
        'expression_confusion': 'Show the cold, arrogant disdain of a Chinese xianxia young master: chin slightly raised, eyes looking down with contempt, mouth in a thin, dismissive line.',
    },
}
NATURAL_SURFACE = ('Preserve the character’s natural body surface, colors, markings and body structure from <Picture 1>. '
                   'Keep the visible torso and lower body free of garments. Retain compatible accessories.')
NATURAL_VIEW_PROMPTS = {
    'face_front': 'Front portrait with the complete head and upper chest.',
    'face_left': 'Profile portrait facing image-right, with the complete head and upper chest.',
    'face_right': 'Profile portrait facing image-left, with the complete head and upper chest.',
    'face_3q_left': 'Three-quarter portrait facing image-right, with the complete head and upper chest.',
    'face_3q_right': 'Three-quarter portrait facing image-left, with the complete head and upper chest.',
    'face_back': 'Portrait directly from behind, with the complete head and upper back.',
    'body_front': 'One complete front view in the character’s natural stance, including the entire silhouette.',
    'body_left': 'One complete profile facing image-right in the character’s natural stance, including the entire silhouette.',
    'body_back': 'One complete view directly from behind in the character’s natural stance, including the entire silhouette.',
    'hands': 'One close-up of the character’s hands or forepaws as shown in the reference. Keep their shape and surface markings.',
    'feet': 'One close-up of the character’s feet or hind paws as shown in the reference. Keep their shape and surface markings.',
}
PRESETS = {**LEGACY_PRESETS, 'head': PORTRAIT_IDS, 'clothing': CLOTHING_IDS, 'detail': CORE_VIEW_IDS}
VIEW_DETAILS = {
    'face_front': ('front portrait', 'One front-facing bust, complete head and hair through the upper chest. Both eyes visible; no waist, legs or feet.'),
    'face_left': ('screen-right-facing profile portrait', 'One strict profile bust, complete head and hair through the upper chest. The nose points to the RIGHT edge of the sheet. One visible eye; no front or three-quarter view.'),
    'face_right': ('screen-left-facing profile portrait', 'One strict profile bust, complete head and hair through the upper chest. The nose points to the LEFT edge of the sheet. One visible eye; preserve asymmetric features rather than mirroring the person.'),
    'face_3q_left': ('screen-right-facing three-quarter portrait', 'One front three-quarter bust at 45 degrees, complete head and hair through the upper chest. The nose points toward the RIGHT edge. Both eyes visible with the farther eye foreshortened; not a front or strict profile view.'),
    'face_3q_right': ('screen-left-facing three-quarter portrait', 'One front three-quarter bust at 45 degrees, complete head and hair through the upper chest. The nose points toward the LEFT edge. Both eyes visible with the farther eye foreshortened; not a front or strict profile view.'),
    'face_back': ('rear portrait', 'One direct rear bust, complete back of head and hair through the upper chest. No face or eyes visible; do not turn the head.'),
    'body_front': ('full-body front', 'One full-body front view in a neutral standing pose. Include the complete head through both feet or footwear, with empty space above the head and beneath the soles.'),
    'body_left': ('screen-right-facing full-body profile', 'One strict full-body profile in a neutral standing pose. Nose, chest and toes point to the RIGHT edge of the sheet. Include the complete head through feet or footwear; preserve asymmetric clothing.'),
    'body_back': ('full-body back', 'One direct rear full-body neutral standing view. Include the complete head through feet or footwear. No face visible; do not turn the head.'),
    'clothing_front': ('clothing front', 'One front-facing clothing detail of the same character wearing the outfit. Crop from the base of the neck to the complete lowest garment edge. Keep the head outside the frame and retain naturally visible arms and hands.'),
    'clothing_back': ('clothing back', 'One direct rear clothing detail of the same character wearing the outfit. Crop from the base of the neck to the complete lowest garment edge. Keep the head outside the frame and retain naturally visible arms and hands.'),
    'hands': ('hands detail', 'One isolated close-up of exactly two complete hands, one left and one right, cropped at the wrists. No head, torso or whole figure.'),
    'feet': ('feet and footwear detail', 'One isolated close-up of exactly one left and one right complete foot or footwear, including visible boot shafts. Show enclosing shoe surfaces as continuous material, with skin only through existing openings. No head, torso or whole figure.'),
    'weapon': ('weapon detail', 'One isolated close-up of the character’s Chinese-style weapon from the reference, such as a jian straight double-edged sword, '
               'a dao single-edged saber or a folding iron war fan; not a Japanese katana. '
               'Show the complete weapon once at a slight diagonal: blade or fan ribs, guard, hilt, pommel, sword tassel and any scabbard. '
               'Keep its shape, length, materials, colors and ornaments. No hands, head, torso or whole figure.'),
    'accessories': ('accessories detail', 'One isolated close-up of the character’s small Chinese-style accessories from the reference, such as a carved jade pendant (yupei), '
                    'a hairpin (zan) or a knotted belt ornament. '
                    'Arrange each accessory once, side by side, with cords and tassels complete. '
                    'Keep their shapes, materials, carvings and colors. No head, hands, torso or whole figure.'),
}
