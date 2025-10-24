from PIL import Image
import numpy as np
import os

def identify_clothing(image_path):
    """
    Identify clothing type and color from image
    Returns: (clothing_type, color_name)
    """
    filename = os.path.basename(image_path).lower()
    
    # Enhanced keyword matching with MORE keywords
    clothing_keywords = {
        # Upper body
        'Shirt': ['shirt', 'tshirt', 't-shirt', 'polo', 'blouse', 'tee', 'top'],
        'Jacket': ['jacket', 'coat', 'blazer', 'outerwear'],
        'Hoodie': ['hoodie', 'sweatshirt', 'sweater'],
        'Sweater': ['sweater', 'cardigan', 'pullover', 'knit'],
        
        # Lower body
        'Jeans': ['jean', 'denim'],
        'Pants': ['pant', 'trouser', 'chino', 'slack', 'cargo', 'trousers'],
        'Shorts': ['short'],
        'Skirt': ['skirt'],
        
        # Full body
        'Dress': ['dress', 'gown', 'frock'],
        
        # Accessories
        'Shoes': ['shoe', 'sneaker', 'boot', 'heel', 'sandal'],
        'Bag': ['bag', 'purse', 'backpack', 'handbag']
    }
    
    # Try to identify from filename
    clothing_type = "Unknown"
    matched_keyword = None
    
    for category, keywords in clothing_keywords.items():
        for keyword in keywords:
            if keyword in filename:
                clothing_type = category
                matched_keyword = keyword
                break
        if clothing_type != "Unknown":
            break
    
    # FALLBACK: Analyze image dimensions if still unknown
    if clothing_type == "Unknown":
        try:
            img = Image.open(image_path)
            width, height = img.size
            aspect_ratio = height / width
            
            print(f"   📐 Image dimensions: {width}x{height} (ratio: {aspect_ratio:.2f})")
            
            # Heuristic based on aspect ratio
            if aspect_ratio > 1.4:
                clothing_type = "Pants"
                print(f"   🤖 Guessed PANTS (tall image)")
            elif aspect_ratio < 1.2:
                clothing_type = "Shirt"
                print(f"   🤖 Guessed SHIRT (wide image)")
            else:
                # Check if image is mostly blue (denim)
                img_small = img.resize((50, 50))
                img_array = np.array(img_small.convert('RGB'))
                avg_color = np.mean(img_array, axis=(0, 1))
                r, g, b = avg_color
                
                if b > r and b > g:  # Blue dominant
                    clothing_type = "Jeans"
                    print(f"   🤖 Guessed JEANS (blue dominant)")
                else:
                    clothing_type = "Shirt"
                    print(f"   🤖 Guessed SHIRT (default)")
        except Exception as e:
            print(f"   ⚠️ Could not analyze dimensions: {e}")
            clothing_type = "Shirt"  # Ultimate fallback
    else:
        print(f"   ✅ Matched keyword '{matched_keyword}' → {clothing_type}")
    
    # Detect color
    try:
        color_name = detect_dominant_color(image_path)
    except Exception as e:
        print(f"   ❌ Color detection failed: {e}")
        color_name = "Blue"
    
    return clothing_type, color_name


def detect_dominant_color(image_path):
    """Detect the dominant color in an image"""
    try:
        img = Image.open(image_path).convert("RGB")
        img.thumbnail((100, 100))
        
        img_array = np.array(img)
        
        # Remove very bright (white background) and very dark pixels
        brightness = np.mean(img_array, axis=2)
        mask = (brightness < 240) & (brightness > 20)
        
        if np.sum(mask) > 50:
            filtered_pixels = img_array[mask]
            avg_color = np.mean(filtered_pixels, axis=0)
        else:
            avg_color = np.mean(img_array, axis=(0, 1))
        
        r, g, b = int(avg_color[0]), int(avg_color[1]), int(avg_color[2])
        
        color_name = rgb_to_color_name(r, g, b)
        print(f"   🎨 Detected color: {color_name} (RGB: {r},{g},{b})")
        
        return color_name
        
    except Exception as e:
        print(f"   ❌ Color detection error: {e}")
        return "Blue"


def rgb_to_color_name(r, g, b):
    """Convert RGB to human-readable color name"""
    
    # White/Very light
    if r > 220 and g > 220 and b > 220:
        return "White"
    
    # Black/Very dark
    if r < 50 and g < 50 and b < 50:
        return "Black"
    
    # Gray (neutral colors)
    if abs(r - g) < 25 and abs(g - b) < 25:
        if 50 <= r <= 220:
            if r < 90:
                return "Dark Gray"
            elif r > 170:
                return "Light Gray"
            return "Gray"
    
    # Calculate saturation
    max_val = max(r, g, b)
    min_val = min(r, g, b)
    
    # Blue (most common for denim/jeans)
    if b > r + 20 and b > g + 20:
        if b > 180:
            return "Bright Blue"
        elif b > 100:
            return "Blue"
        else:
            return "Navy Blue"
    
    # Cyan/Teal
    if b > r and abs(b - g) < 30:
        return "Cyan"
    
    # Green
    if g > r + 20 and g > b + 20:
        if g > 150:
            return "Green"
        else:
            return "Dark Green"
    
    # Red
    if r > g + 30 and r > b + 30:
        if r > 200:
            return "Red"
        else:
            return "Dark Red"
    
    # Orange
    if r > 200 and 100 < g < 180 and b < 120:
        return "Orange"
    
    # Yellow
    if r > 200 and g > 200 and b < 150:
        return "Yellow"
    
    # Pink
    if r > 180 and g > 140 and b > 140:
        return "Pink"
    
    # Purple
    if r > 100 and b > 100 and abs(r - b) < 50 and g < min(r, b) - 20:
        return "Purple"
    
    # Brown/Beige
    if r > 100 and g > 70 and b < 120:
        if r > 180 and g > 150:
            return "Beige"
        elif r > 140:
            return "Tan"
        return "Brown"
    
    # Maroon
    if 80 < r < 150 and g < 60 and b < 60:
        return "Maroon"
    
    # Olive
    if 80 < r < 150 and 80 < g < 150 and b < 80:
        return "Olive"
    
    # Default fallback
    if b > r and b > g:
        return "Blue"
    elif r > g and r > b:
        return "Red"
    elif g > r and g > b:
        return "Green"
    
    return "Gray"