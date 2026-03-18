# 👗 Fashion Store Backend - FastAPI

A fully functional REST API for a Fashion Store built with FastAPI. This project was developed as the final assignment for the Innomatics Research Labs Internship.

## 🚀 Features
* **Product Management:** Full CRUD operations for clothing, shoes, and accessories.
* **Advanced Search:** Filter by category, price, and name.
* **Pagination & Sorting:** Efficiently browse through the inventory.
* **Checkout Workflow:** A multi-step process from stock check to order confirmation.

## 🛠️ Tech Stack
* **Language:** Python
* **Framework:** FastAPI
* **Validation:** Pydantic
* **Server:** Uvicorn

## 📂 Project Structure
* `main.py` - Core application logic and 20+ endpoints.
* `screenshots/` - Visual proof of API testing via Swagger UI.

## ⚙️ How to Run
1. Clone this repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Start the server: `python -m uvicorn main:app --reload`
4. Access API Docs: `http://127.0.0.1:8000/docs`