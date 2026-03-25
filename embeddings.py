import numpy as np
import faiss
import os
import json
from sentence_transformers import SentenceTransformer
from products_data import PRODUCTS

INDEX_PATH = "faiss_index/products.index"
IDS_PATH   = "faiss_index/product_ids.json"

# Load AI model safely
try:
    print("Loading AI model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("AI model loaded successfully!")

except Exception as e:
    # If model fails to load → stop everything
    print(f"ERROR: Could not load AI model: {e}")
    print("Make sure sentence-transformers is installed!")
    model = None


def generate_embeddings():
    """
    CORE FUNCTION 1: generate_embeddings()
    Exception handling added for every step
    """
    try:
        # Step 1 — Check if model loaded correctly
        if model is None:
            raise RuntimeError("AI model is not loaded. Cannot generate embeddings!")

        # Step 2 — Check if products exist
        if not PRODUCTS:
            raise ValueError("No products found! Products list is empty.")

        print(f"Found {len(PRODUCTS)} products. Converting to vectors...")

        texts = []
        product_ids = []

        # Step 3 — Build text list safely
        for p in PRODUCTS:
            try:
                name = p.get("product_name", "")
                description = p.get("description", "")

                if not name:
                    raise ValueError(f"Product ID {p.get('product_id')} has no name!")

                full_text = f"{name}. {description}"
                texts.append(full_text)
                product_ids.append(p["product_id"])

            except ValueError as e:
                print(f"Skipping product due to error: {e}")
                continue

        # Step 4 — Check if we have texts to process
        if not texts:
            raise ValueError("No valid product texts found to convert!")

        # Step 5 — Generate embeddings
        try:
            embeddings = model.encode(texts, show_progress_bar=True)
            embeddings = np.array(embeddings).astype("float32")
        except Exception as e:
            raise RuntimeError(f"Failed to generate embeddings: {e}")

        # Step 6 — Create FAISS index
        try:
            dimension = embeddings.shape[1]
            index = faiss.IndexFlatL2(dimension)
            index.add(embeddings)
        except Exception as e:
            raise RuntimeError(f"Failed to create FAISS index: {e}")

        # Step 7 — Save to disk
        try:
            os.makedirs("faiss_index", exist_ok=True)
            faiss.write_index(index, INDEX_PATH)

            with open(IDS_PATH, "w") as f:
                json.dump(product_ids, f)

            print(f"Done! Saved {index.ntotal} product vectors.")

        except OSError as e:
            raise OSError(f"Failed to save FAISS index to disk: {e}")

        return index, product_ids

    except ValueError as e:
        print(f"ValueError in generate_embeddings: {e}")
        return None, []

    except RuntimeError as e:
        print(f"RuntimeError in generate_embeddings: {e}")
        return None, []

    except OSError as e:
        print(f"OSError in generate_embeddings: {e}")
        return None, []

    except Exception as e:
        print(f"Unexpected error in generate_embeddings: {e}")
        return None, []