# ==========================================
# IRONHACK LAB 3: E-COMMERCE AI AUTOMATION
# Student: [Kinda Faisal]
# 
# APPROACH:
# 1. DATA: Loaded a fashion dataset of 5 products using HuggingFace 'datasets'.
# 2. VISION: Used 'PIL' and 'base64' to encode images for the OpenAI API.
# 3. PROMPTING: Created a structured prompt to act as an Expert Copywriter.
# 4. AI MODEL: Leveraged GPT-4o Vision to analyze visual attributes (colors, logos).
# 5. AUTOMATION: Implemented a loop to batch-process all items into a single JSON file.
# 6. SECURITY: Used '.env' and 'os.getenv' to protect the API key.
# ==========================================

import os
import json
# ... (rest of your code continues below)
import os
import json
import base64
import time
import pandas as pd
from io import BytesIO
from openai import OpenAI
from dotenv import load_dotenv
from datasets import load_dataset 

# 1. Setup Authentication
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 2. Load Dataset
print("Loading product dataset...")
try:
    dataset = load_dataset("ashraq/fashion-product-images-small", split="train[:5]")
    products_df = pd.DataFrame(dataset)
    print(f"✅ Loaded {len(products_df)} products.")
except Exception as e:
    print(f"❌ Error loading dataset: {e}")

# 3. Structure Data
def structure_product_data(df):
    structured_list = []
    for _, row in df.iterrows():
        product = {
            "id": row['id'],
            "name": row['productDisplayName'],
            "category": row['masterCategory'],
            "sub_category": row['subCategory'],
            "image": row['image'],
            "price": 49.99 
        }
        structured_list.append(product)
    return structured_list

my_products = structure_product_data(products_df)

# 4. Helper Functions
def encode_image_to_base64(pil_image):
    buffered = BytesIO()
    if pil_image.mode != 'RGB':
        pil_image = pil_image.convert('RGB')
    pil_image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

def create_product_listing_prompt(product_name, price, category, sub_category):
    return f"""You are an expert e-commerce copywriter. Analyze the product image and create a compelling JSON listing.
Name: {product_name}, Price: ${price}, Category: {category}, Sub-Category: {sub_category}
Return JSON: {{ "title": "", "description": "", "features": [], "keywords": "" }}"""

def generate_listing_from_api(image_base64, prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
                ]}
            ],
            response_format={ "type": "json_object" } 
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"❌ API Error: {e}")
        return None

# 5. Step 6: Batch Processing
all_listings = []
print("\nStarting batch processing for 5 products...")

for index, product in enumerate(my_products):
    print(f"[{index + 1}/5] Processing: {product['name']}")
    
    img_str = encode_image_to_base64(product['image'])
    prompt_text = create_product_listing_prompt(
        product['name'], product['price'], product['category'], product['sub_category']
    )
    
    listing = generate_listing_from_api(img_str, prompt_text)
    
    if listing:
        listing['product_id'] = product['id']
        all_listings.append(listing)
        print("✅ Successfully generated listing")
            
    time.sleep(1)

# 6. Save results
with open("automated_product_listings.json", "w") as f:
    json.dump(all_listings, f, indent=4)

print("\n🚀 LAB COMPLETE! Your file is ready for submission.")
