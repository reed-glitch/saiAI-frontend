import pytest
import os
import tempfile
import cv2
import numpy as np
from PIL import Image
from app.utils.ai_search import AIImageSearch

class TestAIImageSearch:
    """Test suite for AI image search functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.ai_search = AIImageSearch()
        self.test_images_dir = "test_images"
        os.makedirs(self.test_images_dir, exist_ok=True)
        
        # Create test images
        self.create_test_images()
    
    def create_test_images(self):
        """Create test images for testing"""
        # Create different colored test images
        test_configs = [
            {"color": (255, 0, 0), "name": "red_image.jpg"},      # Red
            {"color": (0, 255, 0), "name": "green_image.jpg"},    # Green
            {"color": (0, 0, 255), "name": "blue_image.jpg"},     # Blue
            {"color": (255, 255, 0), "name": "yellow_image.jpg"},  # Yellow
            {"color": (255, 0, 255), "name": "magenta_image.jpg"}, # Magenta
        ]
        
        for config in test_configs:
            # Create solid color image
            image = np.full((100, 100, 3), config["color"], dtype=np.uint8)
            
            # Add some texture/noise
            noise = np.random.randint(0, 50, (100, 100, 3), dtype=np.uint8)
            image = cv2.add(image, noise)
            
            # Save image
            image_path = os.path.join(self.test_images_dir, config["name"])
            cv2.imwrite(image_path, image)
    
    def test_feature_extraction(self):
        """Test feature extraction from images"""
        # Test with a valid image
        image_path = os.path.join(self.test_images_dir, "red_image.jpg")
        features = self.ai_search.extract_image_features(image_path)
        
        assert "error" not in features
        assert "color_histogram" in features
        assert "texture" in features
        assert "edges" in features
        assert "shape" in features
        assert "global" in features
        
        # Test feature types
        assert isinstance(features["color_histogram"], np.ndarray)
        assert isinstance(features["texture"], np.ndarray)
        assert isinstance(features["edges"], np.ndarray)
        assert isinstance(features["shape"], np.ndarray)
        assert isinstance(features["global"], np.ndarray)
    
    def test_feature_extraction_invalid_image(self):
        """Test feature extraction with invalid image"""
        features = self.ai_search.extract_image_features("nonexistent.jpg")
        
        assert "error" in features
        assert features["error"] == "Image file not found"
    
    def test_similarity_calculation(self):
        """Test similarity calculation between images"""
        # Extract features from two different images
        red_features = self.ai_search.extract_image_features(
            os.path.join(self.test_images_dir, "red_image.jpg")
        )
        green_features = self.ai_search.extract_image_features(
            os.path.join(self.test_images_dir, "green_image.jpg")
        )
        
        # Calculate similarity
        similarity = self.ai_search.calculate_similarity(red_features, green_features)
        
        assert 0 <= similarity <= 1
        assert similarity < 0.9  # Different colors should have low similarity
    
    def test_similarity_identical_images(self):
        """Test similarity calculation with identical images"""
        image_path = os.path.join(self.test_images_dir, "red_image.jpg")
        features1 = self.ai_search.extract_image_features(image_path)
        features2 = self.ai_search.extract_image_features(image_path)
        
        # Calculate similarity
        similarity = self.ai_search.calculate_similarity(features1, features2)
        
        assert similarity > 0.95  # Identical images should have high similarity
    
    def test_search_similar_images(self):
        """Test searching for similar images"""
        # Use red image as query
        query_path = os.path.join(self.test_images_dir, "red_image.jpg")
        
        # Get all test images
        image_paths = [
            os.path.join(self.test_images_dir, f)
            for f in os.listdir(self.test_images_dir)
            if f.endswith('.jpg')
        ]
        
        # Search for similar images
        results = self.ai_search.search_similar_images(query_path, image_paths, top_k=3)
        
        assert len(results) <= 3
        assert all("similarity" in result for result in results)
        assert all("image_path" in result for result in results)
        
        # Results should be sorted by similarity (descending)
        if len(results) > 1:
            for i in range(len(results) - 1):
                assert results[i]["similarity"] >= results[i + 1]["similarity"]
    
    def test_search_index_creation(self):
        """Test creating search index"""
        # Get all test images
        image_paths = [
            os.path.join(self.test_images_dir, f)
            for f in os.listdir(self.test_images_dir)
            if f.endswith('.jpg')
        ]
        
        # Create search index
        index = self.ai_search.create_search_index(image_paths)
        
        assert isinstance(index, dict)
        assert len(index) == len(image_paths)
        
        # Verify all images are indexed
        for image_path in image_paths:
            assert image_path in index
            assert "error" not in index[image_path]
    
    def test_caching_mechanism(self):
        """Test feature caching mechanism"""
        image_path = os.path.join(self.test_images_dir, "red_image.jpg")
        
        # First extraction
        features1 = self.ai_search.extract_image_features(image_path)
        
        # Second extraction (should use cache)
        features2 = self.ai_search.extract_image_features(image_path)
        
        # Features should be identical (from cache)
        assert np.array_equal(features1["color_histogram"], features2["color_histogram"])
        assert np.array_equal(features1["texture"], features2["texture"])
    
    def test_edge_cases(self):
        """Test edge cases and error handling"""
        # Test with empty image list
        results = self.ai_search.search_similar_images("nonexistent.jpg", [], top_k=5)
        assert len(results) == 0
        
        # Test with very high top_k
        image_paths = [os.path.join(self.test_images_dir, f) for f in os.listdir(self.test_images_dir) if f.endswith('.jpg')]
        results = self.ai_search.search_similar_images(
            os.path.join(self.test_images_dir, "red_image.jpg"), 
            image_paths, 
            top_k=1000
        )
        assert len(results) <= len(image_paths)
    
    def teardown_method(self):
        """Clean up test environment"""
        # Remove test images
        import shutil
        if os.path.exists(self.test_images_dir):
            shutil.rmtree(self.test_images_dir)

def run_ai_search_tests():
    """Run all AI search tests"""
    test_suite = TestAIImageSearch()
    
    print("🧪 Running saiAI Image Search Tests...")
    print("=" * 50)
    
    try:
        test_suite.setup_method()
        
        # Run tests
        print("✅ Testing feature extraction...")
        test_suite.test_feature_extraction()
        
        print("✅ Testing invalid image handling...")
        test_suite.test_feature_extraction_invalid_image()
        
        print("✅ Testing similarity calculation...")
        test_suite.test_similarity_calculation()
        
        print("✅ Testing identical image similarity...")
        test_suite.test_similarity_identical_images()
        
        print("✅ Testing similar image search...")
        test_suite.test_search_similar_images()
        
        print("✅ Testing search index creation...")
        test_suite.test_search_index_creation()
        
        print("✅ Testing caching mechanism...")
        test_suite.test_caching_mechanism()
        
        print("✅ Testing edge cases...")
        test_suite.test_edge_cases()
        
        test_suite.teardown_method()
        
        print("=" * 50)
        print("🎉 All AI Image Search Tests Passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        test_suite.teardown_method()
        return False

if __name__ == "__main__":
    run_ai_search_tests()