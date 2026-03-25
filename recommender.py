import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from products_data import PRODUCTS

INDEX_PATH = "faiss_index/products.index"
IDS_PATH   = "faiss_index/product_ids.json"

# Load model safely
try:
    model = SentenceTransformer("all-MiniLM-L6-v2")
except Exception as e:
    print(f"ERROR: Could not load AI model: {e}")
    model = None


def load_index():
    """
    Load FAISS index from disk safely
    Raises clear error if index file not found
    """
    try:
        # Check if index file exists
        if not os.path.exists(INDEX_PATH):
            raise FileNotFoundError(
                "FAISS index not found! Please restart the server to generate it."
            )

        index = faiss.read_index(INDEX_PATH)

        # Check if IDs file exists
        if not os.path.exists(IDS_PATH):
            raise FileNotFoundError(
                "Product IDs file not found! Please restart the server."
            )

        with open(IDS_PATH, "r") as f:
            product_ids = json.load(f)

        return index, product_ids

    except FileNotFoundError as e:
        print(f"FileNotFoundError in load_index: {e}")
        raise

    except Exception as e:
        print(f"Unexpected error loading index: {e}")
        raise


def get_product_by_id(product_id):
    """Find product by ID safely"""
    try:
        for p in PRODUCTS:
            if p["product_id"] == product_id:
                return p

        # Product not found
        return None

    except Exception as e:
        print(f"Error finding product {product_id}: {e}")
        return None


def format_result(rank, product, score):
    """Format result safely — handles any missing fields"""
    try:
        return {
            "rank": rank,
            "product_id": product.get("product_id", 0),
            "product_name": product.get("product_name", "Unknown Product"),
            "description": product.get("description", "No description available"),
            "price": product.get("price", 0.0),
            "category": product.get("category", "Unknown"),
            "stock": product.get("stock", 0),
            "image_url": product.get("image_url", ""),
            "similarity_score": round(float(score), 4)
        }
    except Exception as e:
        print(f"Error formatting result: {e}")
        return {}


def recommend_products(query_text: str, top_k: int = 5):
    """
    CORE FUNCTION 2: recommend_products()
    Exception handling for empty query, model failure, search failure
    """
    try:
        # Check if model is loaded
        if model is None:
            raise RuntimeError("AI model is not loaded!")

        # Check if query is empty
        if not query_text or not query_text.strip():
            raise ValueError("Search query cannot be empty!")

        # Check top_k is valid
        if top_k <= 0:
            raise ValueError("top_k must be greater than 0!")

        # Load index
        index, product_ids = load_index()

        # Convert query to vector
        try:
            query_vector = model.encode([query_text]).astype("float32")
        except Exception as e:
            raise RuntimeError(f"Failed to encode query: {e}")

        # Search FAISS
        try:
            distances, indices = index.search(query_vector, top_k)
        except Exception as e:
            raise RuntimeError(f"FAISS search failed: {e}")

        # Build results
        results = []
        for rank, (idx, dist) in enumerate(zip(indices[0], distances[0]), start=1):
            try:
                pid = product_ids[idx]
                product = get_product_by_id(pid)
                if product:
                    score = float(1 / (1 + dist))
                    results.append(format_result(rank, product, score))
            except Exception as e:
                print(f"Error processing result at rank {rank}: {e}")
                continue

        return results

    except ValueError as e:
        print(f"ValueError in recommend_products: {e}")
        return []

    except RuntimeError as e:
        print(f"RuntimeError in recommend_products: {e}")
        return []

    except Exception as e:
        print(f"Unexpected error in recommend_products: {e}")
        return []


def similar_products(product_id: int, top_k: int = 5):
    """
    CORE FUNCTION 3: similar_products()
    Exception handling for invalid product ID, search failure
    """
    try:
        # Check if product_id is valid
        if not isinstance(product_id, int) or product_id <= 0:
            raise ValueError(f"Invalid product ID: {product_id}")

        # Check if model loaded
        if model is None:
            raise RuntimeError("AI model is not loaded!")

        # Load index
        index, product_ids = load_index()

        # Check if product exists in index
        if product_id not in product_ids:
            raise ValueError(f"Product ID {product_id} not found in index!")

        # Get product vector
        try:
            position = product_ids.index(product_id)
            product_vector = index.reconstruct(position).reshape(1, -1)
        except Exception as e:
            raise RuntimeError(f"Failed to get product vector: {e}")

        # Search similar products
        try:
            distances, indices = index.search(product_vector, top_k + 1)
        except Exception as e:
            raise RuntimeError(f"FAISS search failed: {e}")

        # Build results
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            try:
                pid = product_ids[idx]
                if pid == product_id:
                    continue
                product = get_product_by_id(pid)
                if product:
                    score = float(1 / (1 + dist))
                    results.append(format_result(len(results) + 1, product, score))
            except Exception as e:
                print(f"Error processing similar product: {e}")
                continue

            if len(results) == top_k:
                break

        return results

    except ValueError as e:
        print(f"ValueError in similar_products: {e}")
        return {"error": str(e)}

    except RuntimeError as e:
        print(f"RuntimeError in similar_products: {e}")
        return {"error": str(e)}

    except Exception as e:
        print(f"Unexpected error in similar_products: {e}")
        return {"error": f"Unexpected error: {e}"}


def user_recommendations(user_id: str, top_k: int = 5):
    """
    CORE FUNCTION 4: user_recommendations()
    Exception handling for invalid user, empty history, search failure
    """
    try:
        # Check if user_id is valid
        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty!")

        # Simulated user history
        user_history = {
            "user_001": [1],
            "user_002": [3, 6],
            "user_003": [1, 5],
        }

        # Check if user exists
        if user_id not in user_history:
            raise KeyError(f"No purchase history found for user: {user_id}")

        purchased_ids = user_history[user_id]

        # Check if purchase history is empty
        if not purchased_ids:
            raise ValueError(f"Purchase history is empty for user: {user_id}")

        # Load index
        index, product_ids = load_index()

        # Build user profile vector
        purchased_vectors = []
        for pid in purchased_ids:
            try:
                if pid in product_ids:
                    pos = product_ids.index(pid)
                    purchased_vectors.append(index.reconstruct(pos))
                else:
                    print(f"Warning: Product {pid} not found in index, skipping!")
            except Exception as e:
                print(f"Error getting vector for product {pid}: {e}")
                continue

        # Check if we got any vectors
        if not purchased_vectors:
            raise RuntimeError("Could not build user profile — no valid product vectors found!")

        # Average vectors to create user profile
        try:
            user_profile = np.mean(
                purchased_vectors, axis=0
            ).reshape(1, -1).astype("float32")
        except Exception as e:
            raise RuntimeError(f"Failed to build user profile vector: {e}")

        # Search recommendations
        try:
            distances, indices = index.search(
                user_profile, top_k + len(purchased_ids)
            )
        except Exception as e:
            raise RuntimeError(f"FAISS search failed: {e}")

        # Build results
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            try:
                pid = product_ids[idx]
                if pid in purchased_ids:
                    continue
                product = get_product_by_id(pid)
                if product:
                    score = float(1 / (1 + dist))
                    results.append(
                        format_result(len(results) + 1, product, score)
                    )
            except Exception as e:
                print(f"Error processing recommendation: {e}")
                continue

            if len(results) == top_k:
                break

        return results

    except ValueError as e:
        print(f"ValueError in user_recommendations: {e}")
        return {"error": str(e)}

    except KeyError as e:
        print(f"KeyError in user_recommendations: {e}")
        return {"error": str(e)}

    except RuntimeError as e:
        print(f"RuntimeError in user_recommendations: {e}")
        return {"error": str(e)}

    except Exception as e:
        print(f"Unexpected error in user_recommendations: {e}")
        return {"error": f"Unexpected error: {e}"}