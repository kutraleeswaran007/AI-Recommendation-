from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from embeddings import generate_embeddings
from recommender import recommend_products, similar_products, user_recommendations
import os

app = FastAPI(
    title="Kutral AI Recommendation API",
    description="AI-powered product recommendations",
    version="1.0.0"
)

# Allow React frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Runs when server starts — generates embeddings safely"""
    try:
        if not os.path.exists("faiss_index/products.index"):
            print("Generating embeddings for the first time...")
            index, ids = generate_embeddings()

            if index is None:
                print("ERROR: Failed to generate embeddings on startup!")
            else:
                print(f"Startup complete! {index.ntotal} products ready.")
        else:
            print("Embeddings already exist — ready to recommend!")

    except Exception as e:
        print(f"ERROR during startup: {e}")


@app.get("/")
def home():
    try:
        return {
            "message": "Kutral AI Recommendation API is running!",
            "status": "healthy",
            "endpoints": ["/recommend", "/similar/{id}", "/user/{id}/recommendations"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {e}")


@app.get("/recommend")
def get_recommendations(query: str = "", top_k: int = 5):
    """Search products by text query"""
    try:
        # Validate query
        if not query or not query.strip():
            raise HTTPException(
                status_code=400,
                detail="Query cannot be empty! Please type something to search."
            )

        # Validate top_k
        if top_k <= 0 or top_k > 20:
            raise HTTPException(
                status_code=400,
                detail="top_k must be between 1 and 20!"
            )

        results = recommend_products(query, top_k)

        if results is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to get recommendations. Please try again!"
            )

        return {
            "query": query,
            "total_results": len(results),
            "recommendations": results
        }

    except HTTPException:
        raise

    except Exception as e:
        print(f"Unexpected error in /recommend: {e}")
        raise HTTPException(status_code=500, detail=f"Server error: {e}")


@app.get("/similar/{product_id}")
def get_similar(product_id: int, top_k: int = 5):
    """Find products similar to a given product"""
    try:
        # Validate product_id
        if product_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Product ID must be a positive number!"
            )

        results = similar_products(product_id, top_k)

        # Check if error returned
        if isinstance(results, dict) and "error" in results:
            raise HTTPException(status_code=404, detail=results["error"])

        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No similar products found for product ID {product_id}"
            )

        return {
            "product_id": product_id,
            "total_results": len(results),
            "similar_products": results
        }

    except HTTPException:
        raise

    except ValueError as e:
        print(f"ValueError in /similar: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        print(f"Unexpected error in /similar: {e}")
        raise HTTPException(status_code=500, detail=f"Server error: {e}")


@app.get("/user/{user_id}/recommendations")
def get_user_recs(user_id: str, top_k: int = 5):
    """Get personalized recommendations for a user"""
    try:
        # Validate user_id
        if not user_id or not user_id.strip():
            raise HTTPException(
                status_code=400,
                detail="User ID cannot be empty!"
            )

        results = user_recommendations(user_id, top_k)

        # Check if error returned
        if isinstance(results, dict) and "error" in results:
            raise HTTPException(status_code=404, detail=results["error"])

        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No recommendations found for user {user_id}"
            )

        return {
            "user_id": user_id,
            "total_results": len(results),
            "recommendations": results
        }

    except HTTPException:
        raise

    except ValueError as e:
        print(f"ValueError in /user: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        print(f"Unexpected error in /user: {e}")
        raise HTTPException(status_code=500, detail=f"Server error: {e}")