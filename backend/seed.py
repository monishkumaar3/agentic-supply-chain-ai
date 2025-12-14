import random
from datetime import datetime, timedelta
from faker import Faker
from app.database import SessionLocal, engine, Base
from app.models import Customer, Product, Order, OrderItem, Delivery

# Initialize Faker
fake = Faker()

# Create Tables (if they don't exist)
Base.metadata.create_all(bind=engine)

def seed_data():
    session = SessionLocal()
    
    # 1. Clear existing data (Order matters because of Foreign Keys)
    print("🗑️  Cleaning old data...")
    session.query(Delivery).delete()
    session.query(OrderItem).delete()
    session.query(Order).delete()
    session.query(Product).delete()
    session.query(Customer).delete()
    session.commit()

    # 2. Create Products
    print("📦 Creating Products...")
    products = [
        Product(name="Quantum Laptop X1", category="Electronics", price=1200.00, stock_level=50, description="High-performance AI workstation."),
        Product(name="ErgoChair Pro", category="Furniture", price=350.00, stock_level=100, description="Ergonomic mesh chair for long coding sessions."),
        Product(name="Mechanical Keychron K2", category="Electronics", price=85.00, stock_level=5, description="Tactile wireless mechanical keyboard."), # LOW STOCK ANOMALY
        Product(name="NoiseCancel Headphones", category="Electronics", price=250.00, stock_level=30, description="Sony WH-1000XM5 equivalent."),
        Product(name="Smart Coffee Mug", category="Home", price=45.00, stock_level=200, description="App-controlled temperature mug."),
    ]
    session.add_all(products)
    session.commit()
    
    # Refresh to get IDs
    products = session.query(Product).all()

    # 3. Create Customers
    print("busts👥 Creating Customers...")
    customers = []
    for _ in range(20):
        customer = Customer(
            name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number()
        )
        customers.append(customer)
    session.add_all(customers)
    session.commit()
    
    # Refresh
    customers = session.query(Customer).all()

    # 4. Create Orders & Deliveries (The Simulation)
    print("🚚 Generating Orders & Injecting Chaos...")
    
    statuses = ["Processing", "In-Transit", "Delivered", "Delayed", "Lost"]
    
    for i in range(50): # Create 50 orders
        customer = random.choice(customers)
        
        # Random time in the last 30 days
        days_ago = random.randint(0, 30)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        order = Order(
            customer_id=customer.id,
            total_amount=0, # Will calculate below
            status="Completed",
            created_at=created_at
        )
        session.add(order)
        session.commit()

        # Add Items
        num_items = random.randint(1, 3)
        total = 0
        for _ in range(num_items):
            prod = random.choice(products)
            qty = random.randint(1, 2)
            item = OrderItem(order_id=order.id, product_id=prod.id, quantity=qty)
            total += prod.price * qty
            session.add(item)
        
        # Update Order Total
        order.total_amount = total
        session.add(order)
        
        # 5. Create Delivery (The ANOMALY Injection)
        # We force 15% of orders to be 'Delayed' to test the AI
        rand_val = random.random()
        if rand_val < 0.15: 
            status = "Delayed"
            location = "Stuck at Distribution Center"
        elif rand_val < 0.20:
            status = "Lost"
            location = "Unknown"
        else:
            status = "Delivered" if days_ago > 5 else "In-Transit"
            location = "Local Facility"
            
        delivery = Delivery(
            order_id=order.id,
            tracking_number=fake.uuid4(),
            status=status,
            current_location=location,
            estimated_delivery=datetime.now() + timedelta(days=random.randint(2, 5))
        )
        session.add(delivery)

    session.commit()
    print("✅ Database Seeded Successfully!")
    print(f"   - {len(products)} Products")
    print(f"   - {len(customers)} Customers")
    print(f"   - 50 Orders with randomized status")
    session.close()

if __name__ == "__main__":
    seed_data()