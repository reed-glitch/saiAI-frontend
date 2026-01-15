import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import os
from PIL import Image
import hashlib

class AIImageSearch:
    """AI-powered image search for saiAI"""
    
    def __init__(self):
        self.feature_cache = {}
        self.similarity_threshold = 0.7
        
    def extract_image_features(self, image_path: str) -> Dict:
        """Extract multiple types of image features"""
        if not os.path.exists(image_path):
            return {"error": "Image file not found"}
        
        # Check cache first
        cache_key = self._get_file_hash(image_path)
        if cache_key in self.feature_cache:
            return self.feature_cache[cache_key]
        
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                return {"error": "Cannot read image file"}
            
            features = {}
            
            # 1. Color histogram features
            features['color_histogram'] = self._extract_color_histogram(image)
            
            # 2. Texture features (LBP)
            features['texture'] = self._extract_texture_features(image)
            
            # 3. Edge features
            features['edges'] = self._extract_edge_features(image)
            
            # 4. Shape features (contours)
            features['shape'] = self._extract_shape_features(image)
            
            # 5. Global features
            features['global'] = self._extract_global_features(image)
            
            # Cache features
            self.feature_cache[cache_key] = features
            
            return features
            
        except Exception as e:
            return {"error": f"Feature extraction failed: {str(e)}"}
    
    def _get_file_hash(self, file_path: str) -> str:
        """Generate hash for file caching"""
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def _extract_color_histogram(self, image: np.ndarray) -> np.ndarray:
        """Extract color histogram features"""
        # Convert to different color spaces
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        
        # Calculate histograms
        hist_bgr = cv2.calcHist([image], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        hist_hsv = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
        hist_lab = cv2.calcHist([lab], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        
        # Normalize histograms
        cv2.normalize(hist_bgr, hist_bgr, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
        cv2.normalize(hist_hsv, hist_hsv, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
        cv2.normalize(hist_lab, hist_lab, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
        
        # Combine histograms
        combined = np.concatenate([hist_bgr.flatten(), hist_hsv.flatten(), hist_lab.flatten()])
        return combined
    
    def _extract_texture_features(self, image: np.ndarray) -> np.ndarray:
        """Extract texture features using LBP"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Simple texture features
        # Standard deviation of pixel values
        std_dev = np.std(gray)
        
        # Gradient magnitude
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        mean_gradient = np.mean(gradient_magnitude)
        
        return np.array([std_dev, mean_gradient])
    
    def _extract_edge_features(self, image: np.ndarray) -> np.ndarray:
        """Extract edge features"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Canny edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Edge density
        edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
        
        # Edge orientation histogram
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        orientations = np.arctan2(grad_y, grad_x)
        
        # Create orientation histogram
        hist, _ = np.histogram(orientations, bins=8, range=[-np.pi, np.pi])
        hist = hist.astype(float) / hist.sum()
        
        return np.concatenate([[edge_density], hist])
    
    def _extract_shape_features(self, image: np.ndarray) -> np.ndarray:
        """Extract shape features using contours"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Find contours
        contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return np.zeros(10)  # Return zeros if no contours
        
        # Find largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Calculate shape features
        area = cv2.contourArea(largest_contour)
        perimeter = cv2.arcLength(largest_contour, True)
        
        if perimeter > 0:
            circularity = 4 * np.pi * area / (perimeter ** 2)
        else:
            circularity = 0
        
        # Bounding rectangle features
        x, y, w, h = cv2.boundingRect(largest_contour)
        aspect_ratio = w / h if h > 0 else 0
        extent = area / (w * h) if w * h > 0 else 0
        
        # Convex hull features
        hull = cv2.convexHull(largest_contour)
        hull_area = cv2.contourArea(hull)
        solidity = area / hull_area if hull_area > 0 else 0
        
        return np.array([area, perimeter, circularity, aspect_ratio, extent, solidity, x, y, w, h])
    
    def _extract_global_features(self, image: np.ndarray) -> np.ndarray:
        """Extract global image features"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Basic statistics
        mean_intensity = np.mean(gray)
        std_intensity = np.std(gray)
        
        # Brightness and contrast
        brightness = np.mean(image)
        contrast = np.std(image)
        
        # Image moments
        moments = cv2.moments(gray)
        hu_moments = cv2.HuMoments(moments)
        hu_moments = -np.sign(hu_moments) * np.log10(np.abs(hu_moments) + 1e-10)
        
        return np.concatenate([
            [mean_intensity, std_intensity, brightness, contrast],
            hu_moments.flatten()
        ])
    
    def calculate_similarity(self, features1: Dict, features2: Dict) -> float:
        """Calculate similarity between two feature sets"""
        if "error" in features1 or "error" in features2:
            return 0.0
        
        similarity_scores = []
        
        # Compare each feature type
        feature_types = ['color_histogram', 'texture', 'edges', 'shape', 'global']
        
        for feature_type in feature_types:
            if feature_type in features1 and feature_type in features2:
                f1 = features1[feature_type]
                f2 = features2[feature_type]
                
                # Calculate similarity based on feature type
                if feature_type == 'color_histogram':
                    sim = self._histogram_similarity(f1, f2)
                elif feature_type == 'texture':
                    sim = self._vector_similarity(f1, f2)
                elif feature_type == 'edges':
                    sim = self._vector_similarity(f1, f2)
                elif feature_type == 'shape':
                    sim = self._vector_similarity(f1, f2)
                elif feature_type == 'global':
                    sim = self._vector_similarity(f1, f2)
                else:
                    sim = 0.0
                
                similarity_scores.append(sim)
        
        # Weighted average of similarities
        weights = [0.3, 0.15, 0.2, 0.15, 0.2]  # Color is most important
        overall_similarity = np.average(similarity_scores, weights=weights)
        
        return overall_similarity
    
    def _histogram_similarity(self, hist1: np.ndarray, hist2: np.ndarray) -> float:
        """Calculate histogram similarity using correlation"""
        correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
        return max(0, correlation)  # Ensure non-negative
    
    def _vector_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate vector similarity using cosine similarity"""
        # Normalize vectors
        vec1_norm = vec1 / (np.linalg.norm(vec1) + 1e-10)
        vec2_norm = vec2 / (np.linalg.norm(vec2) + 1e-10)
        
        # Cosine similarity
        similarity = np.dot(vec1_norm, vec2_norm)
        return max(0, similarity)  # Ensure non-negative
    
    def search_similar_images(self, query_image_path: str, image_paths: List[str], top_k: int = 10) -> List[Dict]:
        """Search for similar images"""
        query_features = self.extract_image_features(query_image_path)
        
        if "error" in query_features:
            return []
        
        results = []
        
        for image_path in image_paths:
            if image_path == query_image_path:
                continue  # Skip query image
            
            features = self.extract_image_features(image_path)
            
            if "error" not in features:
                similarity = self.calculate_similarity(query_features, features)
                
                if similarity >= self.similarity_threshold:
                    results.append({
                        "image_path": image_path,
                        "similarity": similarity,
                        "features": features
                    })
        
        # Sort by similarity (descending)
        results.sort(key=lambda x: x["similarity"], reverse=True)
        
        # Return top-k results
        return results[:top_k]
    
    def create_search_index(self, image_paths: List[str]) -> Dict:
        """Create search index for all images"""
        print(f"🔍 Creating search index for {len(image_paths)} images...")
        
        index = {}
        processed = 0
        
        for image_path in image_paths:
            features = self.extract_image_features(image_path)
            
            if "error" not in features:
                index[image_path] = features
                processed += 1
                
                if processed % 10 == 0:
                    print(f"   Processed {processed}/{len(image_paths)} images")
        
        print(f"✅ Search index created: {processed}/{len(image_paths)} images indexed")
        return index