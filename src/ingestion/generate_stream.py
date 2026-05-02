import json
import csv
import os
import random
import argparse
from typing import List
from datetime import datetime, timedelta
from faker import Faker
from src.utils.logger import get_logger

logger = get_logger(__name__)
fake = Faker()

def generate_users(raw_dir: str, num_users: int = 50) -> List[str]:
    """Generates metadata about customers in JSON format."""
    users = []
    for _ in range(num_users):
        user = {
            "user_id": fake.uuid4(),
            "name": fake.name(),
            "email": fake.email(),
            "signup_date": fake.date_time_between(start_date="-1y", end_date="now").isoformat()
        }
        users.append(user)
    
    file_path = os.path.join(raw_dir, "users.json")
    with open(file_path, "w") as f:
        for u in users:
            f.write(json.dumps(u) + "\n")
            
    logger.info(f"Generated {num_users} users -> {file_path}")
    return [u["user_id"] for u in users]

def generate_orders(raw_dir: str, user_ids: List[str], num_orders: int = 200) -> None:
    """Generates transactional data in CSV format."""
    if not user_ids:
        logger.warning("No user_ids provided for order generation.")
        return
        
    file_path = os.path.join(raw_dir, "orders.csv")
    statuses = ["completed", "completed", "completed", "pending", "cancelled"]
    
    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "user_id", "total_amount", "order_timestamp", "status"])
        
        for _ in range(num_orders):
            writer.writerow([
                fake.uuid4(),
                random.choice(user_ids),
                round(random.uniform(10.0, 500.0), 2),
                fake.date_time_between(start_date="-30d", end_date="now").isoformat(),
                random.choice(statuses)
            ])
            
    logger.info(f"Generated {num_orders} orders -> {file_path}")

def generate_clickstream(raw_dir: str, user_ids: List[str], num_events: int = 1000) -> None:
    """Generates high-volume event data in JSON format."""
    if not user_ids:
        logger.warning("No user_ids provided for clickstream generation.")
        return
        
    events = ["page_view", "page_view", "add_to_cart", "checkout", "login"]
    file_path = os.path.join(raw_dir, "clickstream.json")
    
    with open(file_path, "w") as f:
        for _ in range(num_events):
            event = {
                "event_id": fake.uuid4(),
                "user_id": random.choice(user_ids),
                "event_type": random.choice(events),
                "device": random.choice(["mobile", "desktop", "tablet"]),
                "timestamp": fake.date_time_between(start_date="-7d", end_date="now").isoformat()
            }
            f.write(json.dumps(event) + "\n")
            
    logger.info(f"Generated {num_events} clickstream events -> {file_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate mock e-commerce data.")
    parser.add_argument("--users", type=int, default=100, help="Number of users to generate")
    parser.add_argument("--orders", type=int, default=500, help="Number of orders to generate")
    parser.add_argument("--events", type=int, default=2000, help="Number of clickstream events to generate")
    parser.add_argument("--output-dir", type=str, default="lakehouse-raw", help="Output directory")
    
    args = parser.parse_args()
    
    logger.info("Starting E-Commerce Data Generation...")
    os.makedirs(args.output_dir, exist_ok=True)
    
    active_user_ids = generate_users(args.output_dir, args.users)
    generate_orders(args.output_dir, active_user_ids, args.orders)
    generate_clickstream(args.output_dir, active_user_ids, args.events)
    
    logger.info("Generation complete.")