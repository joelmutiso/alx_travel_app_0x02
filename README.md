# <p align="center">🌍 ALX Travel App - Chapa Payment Integration</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-active-success.svg?style=for-the-badge" />
  <img src="https://img.shields.io/badge/python-3.9%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/django-4.0%2B-092E20.svg?style=for-the-badge&logo=django&logoColor=white" />
  <img src="https://img.shields.io/badge/payment-Chapa_API-orange.svg?style=for-the-badge" />
  <img src="https://img.shields.io/badge/tasks-Celery-37814A.svg?style=for-the-badge&logo=celery&logoColor=white" />
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=14,16,18&height=150&section=header&text=Secure%20Payment%20Processing&fontSize=35&animation=fadeIn&fontAlignY=38&fontColor=fff" />
</p>

<div align="center">

### 💳 Secure Chapa API integration for payment processing with asynchronous email notifications

*Featuring transaction initiation, server-side verification, and Celery-powered background tasks*

</div>

---

## 📖 Project Overview

This repository (`alx_travel_app_0x02`) extends the ALX Travel App with secure **Chapa API** payment processing integration. The module enables users to initiate bookings and complete transactions securely, featuring a robust payment workflow that includes transaction initiation, server-side verification, and status updates, ensuring data integrity between the application and the payment gateway.

---

## 🚀 Key Features

- ✅ **Secure Payment Initiation** - Integration with Chapa's `v1/transaction/initialize` endpoint to generate secure payment links
- ✅ **Payment Model** - Dedicated Django model (`Payment`) to track transaction references, amounts, and statuses (Pending, Completed, Failed)
- ✅ **Transaction Verification** - Server-side verification that confirms payment validity directly with Chapa before updating the database
- ✅ **Asynchronous Processing** - Celery handles post-payment actions (email confirmations) without blocking the main thread
- ✅ **Error Handling** - Graceful handling of API failures or declined transactions

---

## 🛠️ Technology Stack

| Component | Technology |
|:---|:---|
| **Backend Framework** | Django & Django REST Framework |
| **Payment Gateway** | Chapa API (Ethiopian Payment Gateway) |
| **Task Queue** | Celery with Redis |
| **Database** | PostgreSQL / SQLite |
| **Environment Management** | python-dotenv |

---

## 📂 Directory Structure

```text
alx_travel_app/
│
├── listings/
│   ├── models.py       # Payment model definition
│   ├── views.py        # API views for Initiate and Verify endpoints
│   ├── urls.py         # Route definitions
│   └── serializers.py  # DRF serializers for payment data
│
├── alx_travel_app/
│   ├── settings.py     # Configuration (Chapa keys, Celery config)
│   └── celery.py       # Celery app instance
│
├── manage.py
└── README.md
```

---

## ⚙️ Configuration & Setup

### Prerequisites

- Python 3.8+
- Redis Server (for Celery)
- Chapa Developer Account (for API keys)

### 1️⃣ Installation

```bash
git clone https://github.com/YOUR_USERNAME/alx_travel_app_0x02.git
cd alx_travel_app_0x02
pip install -r requirements.txt
```

### 2️⃣ Environment Variables

Create a `.env` file in the root directory:

```env
DEBUG=True
SECRET_KEY=your_django_secret_key

# Chapa Configuration
CHAPA_SECRET_KEY=CHASECK_TEST-xxxxxxxxxxxxxxxxxxxx
CHAPA_WEBHOOK_SECRET=your_webhook_secret
CHAPA_API_URL=https://api.chapa.co/v1/transaction

# Email Configuration
EMAIL_HOST_USER=your_email@example.com
EMAIL_HOST_PASSWORD=your_email_password
```

### 3️⃣ Database Migration

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4️⃣ Running the Services

**Start Django Development Server:**
```bash
python manage.py runserver
```

**Start Celery Worker (in separate terminal):**
```bash
celery -A alx_travel_app worker -l info
```

---

## 🔌 API Reference

### 1. Initiate Payment

**Endpoint:** `POST /api/payments/initiate/`

Creates a new payment reference and returns the Chapa checkout URL.

**Request Payload:**
```json
{
    "booking_id": 12,
    "amount": "1000",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe"
}
```

**Response:**
```json
{
    "checkout_url": "https://checkout.chapa.co/...",
    "tx_ref": "tx-12345"
}
```

### 2. Verify Payment

**Endpoint:** `GET /api/payments/verify/<tx_ref>/`

Verifies the transaction status with Chapa and updates the local database.

**Response:**
```json
{
    "status": "success",
    "message": "Payment completed successfully",
    "data": {
        "tx_ref": "tx-12345",
        "amount": 1000
    }
}
```

---

## 🧪 Testing

This project uses the **Chapa Sandbox environment** - no real money is processed.

**Testing Workflow:**

1. Use Postman or cURL to hit the **Initiate** endpoint
2. Follow the returned URL to the Chapa test payment page
3. Use Chapa's test card credentials to complete payment
4. Call the **Verify** endpoint to confirm status update in database

**Example cURL Request:**
```bash
curl -X POST http://127.0.0.1:8000/api/payments/initiate/ \
  -H "Content-Type: application/json" \
  -d '{
    "booking_id": 12,
    "amount": "1000",
    "email": "test@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

---

## 📊 Payment Workflow

```
User → Initiate Payment → Chapa Checkout Page → User Completes Payment
                                                          ↓
Verify Payment ← Database Update ← Celery Email Task ← Webhook
```

1. **Initiate:** User submits booking details, system creates payment record
2. **Redirect:** User redirected to Chapa checkout page
3. **Payment:** User completes payment on Chapa's secure platform
4. **Verify:** Backend verifies transaction with Chapa API
5. **Update:** Payment status updated in database
6. **Notify:** Celery sends confirmation email asynchronously

---

## 🛡️ Security Features

- 🔒 Environment-based secret key management
- 🔒 Server-side payment verification
- 🔒 Webhook signature validation
- 🔒 Secure API communication over HTTPS
- 🔒 Transaction reference validation

---

## 📦 Dependencies

```
Django>=4.0
djangorestframework
celery
redis
python-dotenv
requests
```

---
