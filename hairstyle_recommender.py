import random

# Comprehensive hairstyle database
HAIRSTYLES = {
    'formal': [
        'Slick back', 
        'Low ponytail', 
        'Classic bun', 
        'Side part',
        'French twist',
        'Elegant chignon'
    ],
    'casual': [
        'Messy bun', 
        'Loose waves', 
        'Textured crop', 
        'Beach waves',
        'Natural flow',
        'Relaxed ponytail'
    ],
    'elegant': [
        'High bun', 
        'Soft curls', 
        'Hollywood waves', 
        'Vintage rolls',
        'Braided updo',
        'Sophisticated sweep'
    ],
    'sporty': [
        'High ponytail', 
        'Braided ponytail', 
        'Man bun', 
        'Short crop',
        'Athletic bun',
        'Slicked back'
    ],
    'trendy': [
        'Curtain bangs', 
        'Shaggy layers', 
        'Messy side part', 
        'Tousled waves',
        'Wet look',
        'Textured fringe'
    ],
    'edgy': [
        'Undercut style',
        'Spiky texture',
        'Asymmetric cut',
        'Bold quiff',
        'Slick side part'
    ]
}

def recommend_hairstyle(item_a, item_b=None):
    """
    Recommend hairstyle based on outfit combination
    """
    if not item_a:
        return random.choice(HAIRSTYLES['casual'])
    
    type_a = item_a.get('type', '').lower()
    color_a = item_a.get('color', '').lower()
    
    type_b = item_b.get('type', '').lower() if item_b else ''
    color_b = item_b.get('color', '').lower() if item_b else ''
    
    # Rule 1: Formal clothing
    formal_types = ['jacket', 'blazer', 'coat', 'suit']
    if any(ft in type_a or ft in type_b for ft in formal_types):
        return random.choice(HAIRSTYLES['formal'])
    
    # Rule 2: Elegant items
    if 'dress' in type_a or 'dress' in type_b:
        return random.choice(HAIRSTYLES['elegant'])
    
    # Rule 3: Sporty items
    sporty_types = ['shorts', 'hoodie', 'sweatshirt']
    if any(st in type_a or st in type_b for st in sporty_types):
        return random.choice(HAIRSTYLES['sporty'])
    
    # Rule 4: Color-based
    if 'black' in color_a or 'black' in color_b:
        return random.choice(HAIRSTYLES['formal'] + HAIRSTYLES['edgy'])
    
    if 'white' in color_a or 'white' in color_b:
        return random.choice(HAIRSTYLES['casual'] + HAIRSTYLES['elegant'])
    
    if any(blue in (color_a + color_b) for blue in ['blue', 'navy', 'cyan']):
        return random.choice(HAIRSTYLES['casual'] + HAIRSTYLES['trendy'])
    
    # Default
    all_casual = HAIRSTYLES['casual'] + HAIRSTYLES['trendy']
    return random.choice(all_casual)