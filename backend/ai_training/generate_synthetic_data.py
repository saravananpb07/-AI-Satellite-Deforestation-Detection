import os
import random
import cv2
import numpy as np

def create_synthetic_dataset(base_path="dataset", num_train=40, num_val=10):
    """
    Generates synthetic 'satellite' images with 'deforestation' patches 
    so you can test the YOLOv8 training pipeline immediately.
    """
    print(f"🛠️ Generating synthetic satellite dataset in: {base_path}")
    
    # Create directories
    dirs = [
        f"{base_path}/images/train",
        f"{base_path}/images/val",
        f"{base_path}/labels/train",
        f"{base_path}/labels/val"
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        
    def generate_image_and_label(split, index):
        # 1. Create a synthetic "forest" image (green noise)
        img_size = 640
        image = np.zeros((img_size, img_size, 3), dtype=np.uint8)
        
        # Base green color for forest
        image[:] = (34, 139, 34) # Forest Green
        
        # Add some texture/noise to make it look slightly like a canopy
        noise = np.random.randint(-20, 20, (img_size, img_size, 3), dtype=np.int16)
        image = np.clip(image + noise, 0, 255).astype(np.uint8)
        
        # 2. Add 0 to 3 "deforestation" patches (brown areas)
        num_patches = random.randint(1, 3)
        labels = []
        
        for _ in range(num_patches):
            # Random size and position
            pw = random.randint(40, 150)
            ph = random.randint(40, 150)
            px = random.randint(0, img_size - pw)
            py = random.randint(0, img_size - ph)
            
            # Draw brown patch (Dirt/Deforestation)
            cv2.rectangle(image, (px, py), (px+pw, py+ph), (19, 69, 139), -1)
            
            # Calculate YOLO format (normalized center_x, center_y, width, height)
            center_x = (px + pw / 2) / img_size
            center_y = (py + ph / 2) / img_size
            norm_w = pw / img_size
            norm_h = ph / img_size
            
            # class_id is 0
            labels.append(f"0 {center_x:.6f} {center_y:.6f} {norm_w:.6f} {norm_h:.6f}")
            
        # 3. Save image
        img_path = f"{base_path}/images/{split}/synth_{index}.jpg"
        cv2.imwrite(img_path, image)
        
        # 4. Save label
        label_path = f"{base_path}/labels/{split}/synth_{index}.txt"
        with open(label_path, 'w') as f:
            f.write("\n".join(labels))

    # Generate Train split
    print(f"Generating {num_train} training images...")
    for i in range(num_train):
        generate_image_and_label('train', i)
        
    # Generate Val split
    print(f"Generating {num_val} validation images...")
    for i in range(num_val):
        generate_image_and_label('val', i)
        
    print("✅ Synthetic dataset generated successfully!")
    print("You can now run 'python train_yolov8.py' to test the training loop.")

if __name__ == "__main__":
    create_synthetic_dataset()
