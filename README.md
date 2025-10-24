# SmartWardrobe

Starter Flask project that scans wardrobe images and suggests outfit combos + hairstyles.

## Setup

1. Create a virtualenv and install requirements:

    python -m venv venv
    source venv/bin/activate  # on Windows use `venv\Scripts\activate`
    pip install -r requirements.txt

2. Run the app:

    python app.py

3. Open http://127.0.0.1:5000/ in your browser, upload wardrobe item photos (jpg/png) and click "See Suggestions".

## Notes

- This is a starter project. The clothing detector currently uses filename heuristics + a dominant-color heuristic.
- For better clothing recognition, integrate a pre-trained model (CLIP, DeepFashion) or fine-tune a classifier.
- To generate hairstyle preview images, connect to an image-generation API or model.

Enjoy! 🚀
