import os
from src.ingestion.generate_stream import generate_users, generate_orders, generate_clickstream

def test_generate_users(temp_dir):
    user_ids = generate_users(temp_dir, num_users=10)
    assert len(user_ids) == 10
    
    files = os.listdir(temp_dir)
    assert "users.json" in files
    
def test_generate_orders(temp_dir):
    user_ids = ["user1", "user2"]
    generate_orders(temp_dir, user_ids, num_orders=20)
    
    files = os.listdir(temp_dir)
    assert "orders.csv" in files
