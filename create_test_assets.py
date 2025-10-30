#!/usr/bin/env python3
"""
Create sample test images for the TikTok video generator.
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_test_images():
    """Create simple test images for demonstration."""
    output_dir = "assets/images"
    os.makedirs(output_dir, exist_ok=True)
    
    # Target size for TikTok (1080x1920)
    width, height = 1080, 1920
    
    # Create test images with different colors
    colors = [
        ("#FF6B6B", "Level 1", "🎮"),  # Red
        ("#4ECDC4", "Level 2", "🚽"), # Teal  
        ("#45B7D1", "FAIL", "💥"),    # Blue
        ("#96CEB4", "PLAY NOW", "🚀"), # Green
        ("#FFEAA7", "Test 1", "🎉"),   # Yellow
        ("#DDA0DD", "Test 2", "✨"),   # Purple
        ("#98D8C8", "The End", "🎬")   # Mint
    ]
    
    filenames = [
        "level1_bg.png",
        "level2_bg.png", 
        "fail_moment.png",
        "endcard.png",
        "test_image1.png",
        "test_image2.png",
        "test_image3.png"
    ]
    
    for i, (color, text, emoji) in enumerate(colors):
        # Create image
        img = Image.new('RGB', (width, height), color)
        draw = ImageDraw.Draw(img)
        
        # Try to use a system font, fall back to default
        try:
            font_size = 120
            font = ImageFont.truetype("Arial", font_size)
        except:
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
        
        # Draw main text
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        text_x = (width - text_width) // 2
        text_y = (height - text_height) // 2 - 100
        
        # Add text shadow
        shadow_offset = 4
        draw.text((text_x + shadow_offset, text_y + shadow_offset), text, 
                 font=font, fill="#000000")
        draw.text((text_x, text_y), text, font=font, fill="#FFFFFF")
        
        # Draw emoji (larger)
        try:
            emoji_font = ImageFont.truetype("Arial", 200)
        except:
            emoji_font = font
        
        emoji_bbox = draw.textbbox((0, 0), emoji, font=emoji_font)
        emoji_width = emoji_bbox[2] - emoji_bbox[0] 
        emoji_x = (width - emoji_width) // 2
        emoji_y = text_y + text_height + 50
        
        draw.text((emoji_x, emoji_y), emoji, font=emoji_font, fill="#FFFFFF")
        
        # Add decorative elements
        # Draw some circles for visual interest
        for j in range(5):
            circle_x = (width // 6) * (j + 1)
            circle_y = height - 200
            circle_radius = 20 + (j * 10)
            
            circle_color = "#FFFFFF" if j % 2 == 0 else "#000000"
            draw.ellipse([
                circle_x - circle_radius, circle_y - circle_radius,
                circle_x + circle_radius, circle_y + circle_radius
            ], fill=circle_color, outline="#000000", width=3)
        
        # Save image
        filepath = os.path.join(output_dir, filenames[i])
        img.save(filepath)
        print(f"Created: {filepath}")

if __name__ == "__main__":
    create_test_images()
    print("✅ Test images created successfully!")