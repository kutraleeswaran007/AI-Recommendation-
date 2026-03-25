
def get_all_products():
    try:
        products = [
            {
                "product_id": 1,
                "product_name": "Mobile Phone",
                "description": "smartphone mobile phone 200mp camera 5G android phone with long battery life and fast charging",
                "price": 45000.00,
                "category": "electronics",
                "stock": 20,
                "image_url": "https://example.com/images/phone.jpg"
            },
            {
                "product_id": 2,
                "product_name": "Running Shoes",
                "description": "sports shoe running shoe athletic footwear for jogging marathon gym workout training",
                "price": 3999.00,
                "category": "sports",
                "stock": 50,
                "image_url": "https://example.com/images/sports_shoe.jpg"
            },
            {
                "product_id": 3,
                "product_name": "Wireless Headphones",
                "description": "wireless bluetooth headphones noise cancelling over ear headphones for music phone calls",
                "price": 12999.00,
                "category": "electronics",
                "stock": 30,
                "image_url": "https://example.com/images/headphones.jpg"
            },
            {
                "product_id": 4,
                "product_name": "Sports T-Shirt",
                "description": "sports t-shirt gym wear athletic dry fit shirt for running workout football cricket",
                "price": 999.00,
                "category": "sports",
                "stock": 100,
                "image_url": "https://example.com/images/sports_tshirt.jpg"
            },
            {
                "product_id": 5,
                "product_name": "Tablet",
                "description": "tablet 12 inch display for work study drawing gaming with stylus pen support wifi",
                "price": 89000.00,
                "category": "electronics",
                "stock": 15,
                "image_url": "https://example.com/images/tablet.jpg"
            },
            {
                "product_id": 6,
                "product_name": "Cricket Bat",
                "description": "cricket bat sports equipment willow bat for cricket match practice training outdoor",
                "price": 1499.00,
                "category": "sports",
                "stock": 40,
                "image_url": "https://example.com/images/cricket_bat.jpg"
            },
            {
                "product_id": 7,
                "product_name": "Smart TV",
                "description": "smart tv 55 inch 4K ultra HD television with streaming wifi internet android display",
                "price": 55000.00,
                "category": "electronics",
                "stock": 10,
                "image_url": "https://example.com/images/tv.jpg"
            },
            {
                "product_id": 8,
                "product_name": "Football",
                "description": "football soccer ball sports equipment for football match practice training outdoor",
                "price": 799.00,
                "category": "sports",
                "stock": 60,
                "image_url": "https://example.com/images/football.jpg"
            },
            {
                "product_id": 9,
                "product_name": "Bluetooth Speaker",
                "description": "portable wireless bluetooth speaker loud sound music speaker waterproof outdoor speaker",
                "price": 2499.00,
                "category": "electronics",
                "stock": 35,
                "image_url": "https://example.com/images/speaker.jpg"
            },
            {
                "product_id": 10,
                "product_name": "Yoga Mat",
                "description": "yoga mat exercise mat sports fitness mat for yoga gym workout meditation at home",
                "price": 599.00,
                "category": "sports",
                "stock": 75,
                "image_url": "https://example.com/images/yoga_mat.jpg"
            }
        ]

        # Check if list is empty
        if not products:
            raise ValueError("Products list is empty!")

        return products

    except ValueError as e:
        # Specific error — empty list
        print(f"ValueError in products data: {e}")
        return []

    except Exception as e:
        # Any other unexpected error
        print(f"Unexpected error loading products: {e}")
        return []



PRODUCTS = get_all_products()