from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

# 1. Customers: The people the AI talks to
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    
    orders = relationship("Order", back_populates="customer")

# 2. Products: The items the AI analyzes for "Most Sold" trends
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String)
    price = Column(Float, nullable=False)
    stock_level = Column(Integer, default=0)
    
    # Critical for AI: Description helps the AI understand what the product IS
    description = Column(Text) 

# 3. Orders: The core transaction data
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    total_amount = Column(Float)
    status = Column(String, default="Pending") # Pending, Completed, Canceled
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    customer = relationship("Customer", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
    delivery = relationship("Delivery", back_populates="order", uselist=False)

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, default=1)
    
    order = relationship("Order", back_populates="items")
    product = relationship("Product")

# 4. Deliveries: The "Moving Parts" (Vital for Anomaly Detection)
class Delivery(Base):
    __tablename__ = "deliveries"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), unique=True)
    
    # The AI monitors these fields for the "Proactive Outreach"
    tracking_number = Column(String, unique=True)
    status = Column(String, default="Processing") # Processing, In-Transit, Delivered, Delayed, Lost
    current_location = Column(String)
    estimated_delivery = Column(DateTime)
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())

    order = relationship("Order", back_populates="delivery")

# 5. System Logs: Where the AI records its own proactive actions
class SystemLog(Base):
    __tablename__ = "system_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    level = Column(String) # INFO, WARNING, CRITICAL
    message = Column(Text) # "Detected delay in Order #123"
    action_taken = Column(Text) # "Emailed Customer"
    timestamp = Column(DateTime(timezone=True), server_default=func.now())