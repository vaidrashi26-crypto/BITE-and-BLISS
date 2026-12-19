"""
BITE & BLISS - MongoDB Database Layer
Provides connection pooling, collection accessors, schema indexes, and graceful
in-memory fallback when a local MongoDB daemon is not currently running.
"""
import os
import logging
from datetime import datetime, timezone
from pymongo import MongoClient, ASCENDING, TEXT
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "bite_bliss_db")


class InMemoryCollection:
    """Mock collection that mirrors PyMongo interface for offline/sandbox testing."""
    def __init__(self, name):
        self.name = name
        self.docs = []

    def find_one(self, filter_query):
        for doc in self.docs:
            match = True
            for k, v in filter_query.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                return doc.copy()
        return None

    def find(self, filter_query=None):
        if not filter_query:
            return [doc.copy() for doc in self.docs]
        results = []
        for doc in self.docs:
            match = True
            for k, v in filter_query.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                results.append(doc.copy())
        return results

    def insert_one(self, doc):
        from bson import ObjectId
        doc_copy = doc.copy()
        if "_id" not in doc_copy:
            doc_copy["_id"] = ObjectId()
        self.docs.append(doc_copy)
        class InsertResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        return InsertResult(doc_copy["_id"])

    def update_one(self, filter_query, update_doc, upsert=False):
        doc = self.find_one(filter_query)
        if doc:
            for item in self.docs:
                if str(item.get("_id")) == str(doc.get("_id")):
                    if "$set" in update_doc:
                        item.update(update_doc["$set"])
                    if "$push" in update_doc:
                        for field, val in update_doc["$push"].items():
                            if field not in item:
                                item[field] = []
                            item[field].append(val)
                    break
            return True
        elif upsert:
            new_doc = filter_query.copy()
            if "$set" in update_doc:
                new_doc.update(update_doc["$set"])
            self.insert_one(new_doc)
            return True
        return False

    def delete_one(self, filter_query):
        for i, doc in enumerate(self.docs):
            match = True
            for k, v in filter_query.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                del self.docs[i]
                return True
        return False

    def delete_many(self, filter_query):
        before = len(self.docs)
        self.docs = [
            d for d in self.docs
            if not all(d.get(k) == v for k, v in filter_query.items())
        ]
        return before - len(self.docs)

    def count_documents(self, filter_query=None):
        return len(self.find(filter_query))

    def create_index(self, *args, **kwargs):
        pass


class MongoDBClient:
    _instance = None
    _client = None
    _db = None
    _is_mock = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDBClient, cls).__new__(cls)
            cls._instance._init_connection()
        return cls._instance

    def _init_connection(self):
        try:
            self._client = MongoClient(
                MONGO_URI,
                serverSelectionTimeoutMS=2000,
                connectTimeoutMS=2000
            )
            self._client.admin.command('ping')
            self._db = self._client[MONGO_DB_NAME]
            self._is_mock = False
            logger.info("Connected to MongoDB at %s (Database: %s)", MONGO_URI, MONGO_DB_NAME)
            self._create_indexes()
            self._seed_initial_recipes()
        except (ConnectionFailure, ServerSelectionTimeoutError, Exception) as exc:
            logger.warning(
                "MongoDB daemon not reachable at %s. Initializing in-memory fallback store: %s",
                MONGO_URI, exc
            )
            self._is_mock = True
            self._mock_collections = {
                "users": InMemoryCollection("users"),
                "profiles": InMemoryCollection("profiles"),
                "pantries": InMemoryCollection("pantries"),
                "recipes": InMemoryCollection("recipes"),
                "reviews": InMemoryCollection("reviews"),
                "meal_logs": InMemoryCollection("meal_logs"),
                "chat_history": InMemoryCollection("chat_history"),
            }
            self._seed_mock_recipes()

    def _create_indexes(self):
        if self._is_mock:
            return
        try:
            self._db["users"].create_index([("email", ASCENDING)], unique=True)
            self._db["profiles"].create_index([("user_id", ASCENDING)], unique=True)
            self._db["pantries"].create_index([("user_id", ASCENDING)], unique=True)
            self._db["recipes"].create_index([("title", TEXT)])
            self._db["reviews"].create_index([("recipe_id", ASCENDING)])
            self._db["meal_logs"].create_index([("user_id", ASCENDING), ("date", ASCENDING)])
        except Exception as e:
            logger.warning("Index creation warning: %s", e)

    def get_collection(self, name):
        if self._is_mock:
            if name not in self._mock_collections:
                self._mock_collections[name] = InMemoryCollection(name)
            return self._mock_collections[name]
        return self._db[name]

    def _seed_initial_recipes(self):
        recipes_col = self.get_collection("recipes")
        if recipes_col.count_documents({}) == 0:
            for r in get_seed_recipes():
                recipes_col.insert_one(r)
            logger.info("Seeded %d initial recipes into MongoDB.", len(get_seed_recipes()))

    def _seed_mock_recipes(self):
        col = self._mock_collections["recipes"]
        if col.count_documents({}) == 0:
            for r in get_seed_recipes():
                col.insert_one(r)


def get_db():
    return MongoDBClient()


def get_seed_recipes():
    """Curated recipe dataset with ratings, reviews, allergy tags, and condition suitability."""
    return [
        {
            "recipe_id": "salmon-quinoa-greens",
            "title": "Pan-Seared Salmon over Lemon Quinoa & Wilted Greens",
            "description": "Omega-3 rich wild salmon fillet over fluffy tri-color quinoa with garlic baby spinach and ripe avocado.",
            "prep_time_minutes": 10,
            "cook_time_minutes": 12,
            "servings": 2,
            "difficulty": "Intermediate",
            "rating": 4.9,
            "reviews_count": 1420,
            "featured": True,
            "allergens": ["fish"],  # Tree-nut free, Dairy free, Gluten free
            "diet_tags": ["high_protein", "mediterranean", "gluten_free", "dairy_free"],
            "condition_suitability": ["pcos", "diabetes_type_2", "hypertension"],
            "glycemic_index": "Low",
            "macros_per_serving": {
                "calories": 520,
                "protein_g": 38,
                "carbs_g": 32,
                "fats_g": 22,
                "fiber_g": 7,
                "sodium_mg": 380
            },
            "ingredients": [
                {"name": "Wild Salmon", "amount": 2, "unit": "pieces (6oz each)", "in_pantry": True},
                {"name": "Organic Quinoa", "amount": 0.75, "unit": "cups dry", "in_pantry": True},
                {"name": "Baby Spinach", "amount": 2, "unit": "cups packed", "in_pantry": True},
                {"name": "Hass Avocado", "amount": 1, "unit": "medium", "in_pantry": True},
                {"name": "Cold-Pressed Olive Oil", "amount": 1.5, "unit": "tbsp", "in_pantry": True},
                {"name": "Fresh Lemon", "amount": 1, "unit": "whole", "in_pantry": False}
            ],
            "instructions": [
                "Rinse quinoa. Simmer in 1.5 cups water for 14 minutes until tender and fluffy.",
                "Heat olive oil in a skillet over medium-high. Sear seasoned salmon fillet skin-down for 4 minutes, flip for 3 minutes.",
                "Toss baby spinach and garlic in the hot pan for 60 seconds until wilted.",
                "Fold greens into warm quinoa with fresh lemon juice. Top with sliced avocado and salmon."
            ],
            "reviews": [
                {
                    "review_id": "rev_1",
                    "user_name": "Dr. Sarah Lin, RD",
                    "user_avatar": "👩🏻‍⚕️",
                    "rating": 5,
                    "date": "2 days ago",
                    "comment": "Outstanding formulation for my PCOS patients! The balance of soluble fiber and EPA/DHA omega-3s completely blunts postprandial glucose surges.",
                    "verified_cook": True
                },
                {
                    "review_id": "rev_2",
                    "user_name": "Marcus Chen",
                    "user_avatar": "🏃🏻‍♂️",
                    "rating": 5,
                    "date": "1 week ago",
                    "comment": "38g protein with zero lactose! Cooked this after an intense run. Simple, clean, and delicious.",
                    "verified_cook": True
                }
            ]
        },
        {
            "recipe_id": "garlic-quinoa-avocado-skillet",
            "title": "Crispy Garlic-Herb Quinoa Skillet with Sliced Avocado",
            "description": "Quick pan-toasted quinoa with crushed garlic, wilted baby greens, and diced creamy avocado seasoned with sea salt.",
            "prep_time_minutes": 5,
            "cook_time_minutes": 10,
            "servings": 2,
            "difficulty": "Beginner",
            "rating": 4.8,
            "reviews_count": 890,
            "featured": True,
            "allergens": [],  # Completely allergen free
            "diet_tags": ["vegetarian", "vegan", "mediterranean", "gluten_free", "dairy_free"],
            "condition_suitability": ["pcos", "diabetes_type_2", "high_cholesterol", "hypertension"],
            "glycemic_index": "Low",
            "macros_per_serving": {
                "calories": 410,
                "protein_g": 18,
                "carbs_g": 48,
                "fats_g": 16,
                "fiber_g": 11,
                "sodium_mg": 240
            },
            "ingredients": [
                {"name": "Organic Quinoa", "amount": 1.0, "unit": "cup cooked", "in_pantry": True},
                {"name": "Hass Avocado", "amount": 1, "unit": "medium", "in_pantry": True},
                {"name": "Baby Spinach", "amount": 3, "unit": "cups", "in_pantry": True},
                {"name": "Cold-Pressed Olive Oil", "amount": 1.0, "unit": "tbsp", "in_pantry": True},
                {"name": "Smoked Paprika", "amount": 0.5, "unit": "tsp", "in_pantry": False}
            ],
            "instructions": [
                "Warm olive oil in a skillet over medium heat.",
                "Add cooked quinoa and spread evenly; crisp undisturbed for 3-4 minutes.",
                "Add spinach until gently wilted.",
                "Serve immediately topped with diced ripe avocado and paprika."
            ],
            "reviews": [
                {
                    "review_id": "rev_3",
                    "user_name": "Elena Rostova",
                    "user_avatar": "👩🏼",
                    "rating": 5,
                    "date": "3 days ago",
                    "comment": "Saved my Monday night dinner! The crisp texture on the bottom of the quinoa is divine.",
                    "verified_cook": True
                }
            ]
        },
        {
            "recipe_id": "mediterranean-chickpea-power-bowl",
            "title": "Mediterranean Herb Chickpea & Cucumber Power Bowl",
            "description": "Crisp cucumbers, fiber-dense chickpeas, wilted greens, and zesty tahini dressing.",
            "prep_time_minutes": 12,
            "cook_time_minutes": 0,
            "servings": 2,
            "difficulty": "Beginner",
            "rating": 4.95,
            "reviews_count": 2150,
            "featured": True,
            "allergens": ["sesame"],
            "diet_tags": ["vegan", "vegetarian", "mediterranean", "gluten_free"],
            "condition_suitability": ["pcos", "diabetes_type_2", "high_cholesterol"],
            "glycemic_index": "Low",
            "macros_per_serving": {
                "calories": 440,
                "protein_g": 20,
                "carbs_g": 52,
                "fats_g": 18,
                "fiber_g": 14,
                "sodium_mg": 310
            },
            "ingredients": [
                {"name": "Cooked Chickpeas", "amount": 1.5, "unit": "cups", "in_pantry": True},
                {"name": "English Cucumber", "amount": 1, "unit": "medium diced", "in_pantry": True},
                {"name": "Baby Spinach", "amount": 2, "unit": "cups", "in_pantry": True},
                {"name": "Tahini", "amount": 2, "unit": "tbsp", "in_pantry": True},
                {"name": "Cold-Pressed Olive Oil", "amount": 1, "unit": "tbsp", "in_pantry": True}
            ],
            "instructions": [
                "Toss chickpeas with olive oil, sea salt, and lemon zest in a wide bowl.",
                "Fold in diced cucumber and fresh greens.",
                "Drizzle organic tahini dressing evenly over the bowl."
            ],
            "reviews": [
                {
                    "review_id": "rev_4",
                    "user_name": "Devon Miller",
                    "user_avatar": "👨🏽",
                    "rating": 5,
                    "date": "4 days ago",
                    "comment": "Zero cooking required! Perfect 12-minute lunch that doesn't trigger an afternoon sugar crash.",
                    "verified_cook": True
                }
            ]
        },
        {
            "recipe_id": "golden-turmeric-tofu-stirfry",
            "title": "Golden Turmeric Ginger Tofu & Crisp Veggie Skillet",
            "description": "High-protein pressed tofu cubes crusted in anti-inflammatory turmeric and ginger with broccoli and bell peppers.",
            "prep_time_minutes": 8,
            "cook_time_minutes": 12,
            "servings": 2,
            "difficulty": "Beginner",
            "rating": 4.85,
            "reviews_count": 1180,
            "featured": True,
            "allergens": ["soy"],
            "diet_tags": ["vegan", "high_protein", "gluten_free", "dairy_free"],
            "condition_suitability": ["pcos", "hypertension", "high_cholesterol"],
            "glycemic_index": "Low",
            "macros_per_serving": {
                "calories": 390,
                "protein_g": 26,
                "carbs_g": 24,
                "fats_g": 20,
                "fiber_g": 8,
                "sodium_mg": 280
            },
            "ingredients": [
                {"name": "Tofu Firm", "amount": 14, "unit": "oz pressed", "in_pantry": True},
                {"name": "Bell Pepper", "amount": 1, "unit": "sliced", "in_pantry": True},
                {"name": "Garlic Cloves", "amount": 3, "unit": "minced", "in_pantry": True},
                {"name": "Ground Turmeric", "amount": 1, "unit": "tsp", "in_pantry": True},
                {"name": "Cold-Pressed Olive Oil", "amount": 1, "unit": "tbsp", "in_pantry": True}
            ],
            "instructions": [
                "Cube firm tofu and dust with turmeric, black pepper, and sea salt.",
                "Pan-sear in hot olive oil for 6 minutes until golden and crisp.",
                "Add sliced peppers and minced garlic, sautéing for 4 minutes until tender-crisp."
            ],
            "reviews": [
                {
                    "review_id": "rev_5",
                    "user_name": "Amina K.",
                    "user_avatar": "🧕🏽",
                    "rating": 5,
                    "date": "5 days ago",
                    "comment": "The turmeric crust gives the tofu amazing color and bite. Excellent anti-inflammatory meal!",
                    "verified_cook": True
                }
            ]
        }
    ]
