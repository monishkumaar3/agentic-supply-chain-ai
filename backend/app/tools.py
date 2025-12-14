import smtplib
import os 
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from sqlalchemy import func
from .database import SessionLocal
from .models import Order, Delivery, Product, OrderItem, SystemLog

# 1. THE TRUTH SEEKER (Database Query)
def check_delivery_status(order_id: int):
    """
    Fetches the delivery status and location for a specific order ID.
    Use this when a user asks 'Where is my order?'.
    """
    session = SessionLocal()
    try:
        delivery = session.query(Delivery).filter(Delivery.order_id == order_id).first()
        if not delivery:
            return {"error": "Order ID not found."}
        
        return {
            "order_id": order_id,
            "status": delivery.status,
            "location": delivery.current_location,
            "estimated_delivery": str(delivery.estimated_delivery)
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        session.close()

# 2. THE ANALYST (Aggregation)
def get_business_metrics():
    """
    Calculates total revenue and identifies the best-selling product.
    Use this when asking about business performance.
    """
    session = SessionLocal()
    try:
        # Calculate Total Revenue
        total_revenue = session.query(func.sum(Order.total_amount)).scalar() or 0.0
        
        # Find Best Selling Product
        # This joins Products with OrderItems to count sales
        best_seller = session.query(
            Product.name, func.count(OrderItem.product_id).label('count')
        ).join(OrderItem).group_by(Product.name).order_by(func.count(OrderItem.product_id).desc()).first()

        return {
            "total_revenue": round(total_revenue, 2),
            "top_product": best_seller[0] if best_seller else "No sales yet",
            "sales_count": best_seller[1] if best_seller else 0
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        session.close()

# 3. THE ACTOR (Proactive Alert)
def escalate_issue(reason: str, order_id: int = None):
    """
    Triggers a high-priority alert and sends an email via Ethereal.
    """
    session = SessionLocal()
    status_msg = ""
    
    try:
        # 1. Print to console
        print(f"\n[🚨 ALERT TRIGGERED] Reason: {reason}")
        
        # 2. Save to Database
        log_entry = SystemLog(
            level="CRITICAL",
            message=reason,
            action_taken="Email Sent (Ethereal)",
        )
        session.add(log_entry)
        session.commit()
        
        # 3. SEND EMAIL (Updated for Ethereal/STARTTLS)
        sender_email = os.getenv("EMAIL_SENDER")
        sender_password = os.getenv("EMAIL_PASSWORD")
        receiver_email = os.getenv("EMAIL_RECEIVER")
        smtp_server = os.getenv("EMAIL_SMTP_SERVER", "smtp.ethereal.email")
        smtp_port = int(os.getenv("EMAIL_PORT", 587))
        
        if sender_email and sender_password:
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = receiver_email
            msg['Subject'] = f"🚨 AI SYSTEM ALERT: {reason}"
            
            body = f"""
            <h3>⚠️ Agentic AI System Alert</h3>
            <p><strong>Reason:</strong> {reason}</p>
            <p><strong>Related Order ID:</strong> {order_id if order_id else 'N/A'}</p>
            <p><small>View this email at https://ethereal.email/messages</small></p>
            """
            msg.attach(MIMEText(body, 'html'))
            
            # Connect to SMTP Server (STARTTLS method)
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls() # Secure the connection
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            status_msg = "Alert logged and Email sent to Ethereal."
        else:
            status_msg = "Alert logged (Email skipped: Credentials missing)."

        return {"status": status_msg, "reason": reason}

    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return {"error": str(e)}
    finally:
        session.close()
# ... existing imports ...
# Add this new function to the end of the file

def scan_delayed_orders():
    """
    Scans the entire database for orders that are marked as 'Delayed' or 'Lost'.
    Returns a list of order IDs that need attention.
    """
    session = SessionLocal()
    try:
        # Find deliveries where status is 'Delayed' or 'Lost'
        problem_orders = session.query(Delivery).filter(
            Delivery.status.in_(["Delayed", "Lost"])
        ).all()
        
        if not problem_orders:
            return "No anomalies detected. All systems normal."
            
        # Return a summary of problems
        return f"Found {len(problem_orders)} problematic orders. IDs: {[d.order_id for d in problem_orders]}"
    except Exception as e:
        return {"error": str(e)}
    finally:
        session.close()