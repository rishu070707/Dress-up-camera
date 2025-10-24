from flask import Flask, render_template, request, redirect, url_for, send_from_directory, jsonify
import os
import json
import time
from werkzeug.utils import secure_filename
from model.clothing_detector import identify_clothing
from hairstyle_recommender import recommend_hairstyle

# --- Config ---
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(APP_ROOT, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
WARDROBE_FILE = os.path.join(APP_ROOT, 'wardrobe_data.json')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# --- Helpers ---
def load_wardrobe():
    """Load wardrobe data from JSON file"""
    if os.path.exists(WARDROBE_FILE):
        try:
            with open(WARDROBE_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading wardrobe: {e}")
            return []
    return []

def save_wardrobe(data):
    """Save wardrobe data to JSON file"""
    try:
        with open(WARDROBE_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving wardrobe: {e}")

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def categorize_wardrobe(wardrobe):
    """
    Categorize wardrobe items into upper body, lower body, dresses, and outerwear
    WITH AUTO-CLASSIFICATION for Unknown items
    """
    upper_body = []
    lower_body = []
    dresses = []
    outerwear = []
    unknown_items = []
    
    print("\n" + "="*60)
    print("🔍 CATEGORIZING WARDROBE")
    print("="*60)
    
    for item in wardrobe:
        item_type = item.get('type', '').lower()
        filename = item.get('filename', '')
        
        print(f"\n📦 Processing: {filename}")
        print(f"   Type: {item_type}")
        print(f"   Color: {item.get('color', 'Unknown')}")
        
        # Upper body items
        if item_type in ['shirt', 'blouse', 'top', 'polo', 't-shirt', 'tshirt']:
            upper_body.append(item)
            print(f"   ✅ Categorized as: UPPER BODY")
        
        # Lower body items
        elif item_type in ['jeans', 'pants', 'shorts', 'skirt', 'trousers', 'pant']:
            lower_body.append(item)
            print(f"   ✅ Categorized as: LOWER BODY")
        
        # Dresses (standalone)
        elif item_type == 'dress':
            dresses.append(item)
            print(f"   ✅ Categorized as: DRESS")
        
        # Outerwear/Layers
        elif item_type in ['jacket', 'blazer', 'coat', 'hoodie', 'sweater', 'cardigan']:
            outerwear.append(item)
            print(f"   ✅ Categorized as: OUTERWEAR")
        
        # Unknown items
        else:
            unknown_items.append(item)
            print(f"   ⚠️ Marked as: UNKNOWN (will auto-classify)")
    
    # AUTO-CLASSIFY UNKNOWN ITEMS
    if unknown_items:
        print(f"\n🤖 AUTO-CLASSIFYING {len(unknown_items)} UNKNOWN ITEMS...")
        
        for i, item in enumerate(unknown_items):
            filename = item.get('filename', '').lower()
            
            # Try to guess from filename patterns
            if any(word in filename for word in ['jean', 'pant', 'trouser', 'bottom', 'leg', 'cargo']):
                item['type'] = 'Jeans'
                lower_body.append(item)
                print(f"   🔄 {item['filename']} → JEANS (filename clue)")
            elif any(word in filename for word in ['shirt', 'top', 'tee', 'polo', 'blouse']):
                item['type'] = 'Shirt'
                upper_body.append(item)
                print(f"   🔄 {item['filename']} → SHIRT (filename clue)")
            else:
                # Alternate between upper and lower to balance
                if i % 2 == 0 or len(lower_body) == 0:
                    item['type'] = 'Jeans'
                    lower_body.append(item)
                    print(f"   🔄 {item['filename']} → JEANS (auto-balanced)")
                else:
                    item['type'] = 'Shirt'
                    upper_body.append(item)
                    print(f"   🔄 {item['filename']} → SHIRT (auto-balanced)")
    
    print("\n" + "="*60)
    print("📊 FINAL CATEGORY COUNTS:")
    print(f"   Upper body (tops/shirts): {len(upper_body)}")
    print(f"   Lower body (pants/jeans): {len(lower_body)}")
    print(f"   Dresses: {len(dresses)}")
    print(f"   Outerwear (jackets): {len(outerwear)}")
    print("="*60 + "\n")
    
    return {
        'upper': upper_body,
        'lower': lower_body,
        'dresses': dresses,
        'outerwear': outerwear,
        'accessories': []
    }

def create_outfit_combinations(categories):
    """
    Create smart outfit combinations based on fashion rules
    """
    suggestions = []
    
    upper = categories['upper']
    lower = categories['lower']
    dresses = categories['dresses']
    outerwear = categories['outerwear']
    
    print("\n" + "="*60)
    print("👔 CREATING OUTFIT COMBINATIONS")
    print("="*60)
    
    # Rule 1: Pair upper body with lower body (basic combinations)
    combo_count = 0
    for top in upper:
        for bottom in lower:
            # Skip if same item
            if top['filename'] == bottom['filename']:
                continue
            
            combo_count += 1
            hairstyle = recommend_hairstyle(top, bottom)
            description = f"Stylish combination of {top['color']} {top['type']} with {bottom['color']} {bottom['type']}"
            
            suggestions.append({
                'item_a': top,
                'item_b': bottom,
                'item_c': None,
                'hairstyle': hairstyle,
                'description': description
            })
            
            print(f"✅ Combo #{combo_count}: {top['type']} + {bottom['type']}")
    
    # Rule 2: Add outerwear to create layered looks
    if outerwear and len(suggestions) > 0:
        print(f"\n🧥 Adding {len(outerwear)} outerwear items to create layered looks...")
        base_combos = suggestions[:min(3, len(suggestions))]
        
        for combo in base_combos:
            for outer in outerwear[:2]:
                if outer['filename'] != combo['item_a']['filename']:
                    combo_count += 1
                    hairstyle = recommend_hairstyle(combo['item_a'], outer)
                    description = f"Layered look with {outer['color']} {outer['type']} over {combo['item_a']['type']} and {combo['item_b']['type']}"
                    
                    suggestions.append({
                        'item_a': combo['item_a'],
                        'item_b': combo['item_b'],
                        'item_c': outer,
                        'hairstyle': hairstyle,
                        'description': description
                    })
                    
                    print(f"✅ Layered Combo #{combo_count}: {combo['item_a']['type']} + {combo['item_b']['type']} + {outer['type']}")
    
    # Rule 3: Dresses as standalone outfits
    if dresses:
        print(f"\n👗 Adding {len(dresses)} dress outfits...")
        for dress in dresses:
            combo_count += 1
            hairstyle = recommend_hairstyle(dress, {'type': 'dress', 'color': dress['color']})
            description = f"Elegant {dress['color']} {dress['type']} - perfect for any occasion"
            
            suggestions.append({
                'item_a': dress,
                'item_b': None,
                'item_c': None,
                'hairstyle': hairstyle,
                'description': description
            })
            
            print(f"✅ Dress Outfit #{combo_count}: {dress['type']}")
    
    print(f"\n🎉 TOTAL COMBINATIONS CREATED: {len(suggestions)}")
    print("="*60 + "\n")
    
    return suggestions

# --- Routes ---
@app.route('/')
def index():
    """Home page showing wardrobe"""
    wardrobe = load_wardrobe()
    categories = categorize_wardrobe(wardrobe)
    
    stats = {
        'total': len(wardrobe),
        'upper': len(categories['upper']),
        'lower': len(categories['lower']),
        'dresses': len(categories['dresses']),
        'outerwear': len(categories['outerwear'])
    }
    
    return render_template('index.html', wardrobe=wardrobe, stats=stats)


@app.route('/upload', methods=['POST'])
def upload():
    """Handle file uploads"""
    files = request.files.getlist('images')
    
    if not files or files[0].filename == '':
        return jsonify({'error': 'No files selected'}), 400

    wardrobe = load_wardrobe()
    uploaded_count = 0

    print("\n" + "="*60)
    print("📤 UPLOADING NEW ITEMS")
    print("="*60)

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

            # Make unique filename if exists
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(save_path):
                filename = f"{base}_{counter}{ext}"
                save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                counter += 1

            # Save file
            file.save(save_path)
            print(f"\n📁 Saved: {filename}")
            
            # Identify clothing type and color
            try:
                cloth_type, color = identify_clothing(save_path)
                print(f"   🔍 Detected: {cloth_type} - {color}")
            except Exception as e:
                print(f"   ❌ Error identifying: {e}")
                cloth_type, color = "Unknown", "Blue"
            
            item = {
                'path': os.path.relpath(save_path, APP_ROOT).replace('\\', '/'),
                'filename': filename,
                'type': cloth_type,
                'color': color
            }
            wardrobe.append(item)
            uploaded_count += 1

    save_wardrobe(wardrobe)
    print(f"\n✅ Successfully uploaded {uploaded_count} items")
    print("="*60 + "\n")
    
    return redirect(url_for('index'))


@app.route('/suggest', methods=['GET'])
def suggest():
    """Generate outfit suggestions (with delay for UI)"""
    wardrobe = load_wardrobe()
    
    if len(wardrobe) < 2:
        return render_template('result.html', 
                             suggestions=[], 
                             message="Add at least 2 items to your wardrobe to get outfit suggestions!")
    
    # Categorize items
    categories = categorize_wardrobe(wardrobe)
    
    # Check if we have enough variety
    has_items = (len(categories['upper']) > 0 or 
                 len(categories['lower']) > 0 or 
                 len(categories['dresses']) > 0)
    
    if not has_items:
        return render_template('result.html', 
                             suggestions=[], 
                             message="Could not categorize your items. Please upload more clothing!")
    
    # Create combinations
    suggestions = create_outfit_combinations(categories)
    
    if not suggestions:
        return render_template('result.html', 
                             suggestions=[], 
                             message="Not enough variety! The system needs different types of clothing to create outfits.")
    
    # Simulate processing time for better UX
    time.sleep(1)
    
    return render_template('result.html', suggestions=suggestions[:15])


@app.route('/api/suggest', methods=['GET'])
def api_suggest():
    """AJAX endpoint to get suggestions asynchronously"""
    wardrobe = load_wardrobe()
    
    if len(wardrobe) < 2:
        return jsonify({'suggestions': [], 'message': 'Add more items to your wardrobe'})
    
    categories = categorize_wardrobe(wardrobe)
    suggestions = create_outfit_combinations(categories)
    
    return jsonify({'suggestions': suggestions[:15], 'total': len(suggestions)})


@app.route('/delete/<filename>', methods=['POST'])
def delete_item(filename):
    """Delete an item from wardrobe"""
    wardrobe = load_wardrobe()
    
    # Find and remove item
    wardrobe = [item for item in wardrobe if item['filename'] != filename]
    save_wardrobe(wardrobe)
    
    # Try to delete file
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"🗑️ Deleted: {filename}")
    except Exception as e:
        print(f"Error deleting file: {e}")
    
    return redirect(url_for('index'))


@app.route('/clear')
def clear_wardrobe():
    """Clear entire wardrobe"""
    print("\n🗑️ CLEARING ENTIRE WARDROBE...")
    
    # Delete JSON file
    save_wardrobe([])
    
    # Delete all uploaded files
    try:
        deleted_count = 0
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
                deleted_count += 1
        print(f"✅ Deleted {deleted_count} files")
    except Exception as e:
        print(f"Error clearing uploads: {e}")
    
    return redirect(url_for('index'))


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/stats')
def stats():
    """Get wardrobe statistics"""
    wardrobe = load_wardrobe()
    categories = categorize_wardrobe(wardrobe)
    
    color_distribution = {}
    for item in wardrobe:
        color = item.get('color', 'Unknown')
        color_distribution[color] = color_distribution.get(color, 0) + 1
    
    return jsonify({
        'total_items': len(wardrobe),
        'upper_body': len(categories['upper']),
        'lower_body': len(categories['lower']),
        'dresses': len(categories['dresses']),
        'outerwear': len(categories['outerwear']),
        'color_distribution': color_distribution
    })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎨 FASHION OUTFIT RECOMMENDER")
    print("="*60)
    print(f"📁 Upload folder: {UPLOAD_FOLDER}")
    print(f"💾 Wardrobe file: {WARDROBE_FILE}")
    print(f"🌐 Server: http://127.0.0.1:5000")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)