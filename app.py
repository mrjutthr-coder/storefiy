import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"

from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

import random

import barcode
from barcode.writer import ImageWriter

from reportlab.pdfgen import canvas

app = Flask(__name__)

# =========================================================
# DATABASE
# =========================================================

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================================================
# MODELS
# =========================================================

class Product(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(200))

    price = db.Column(db.Float)

    quantity = db.Column(db.Integer)

    barcode = db.Column(db.String(200))


class Customer(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(200))

    father_name = db.Column(db.String(200))

    customer_code = db.Column(db.String(100))

    department = db.Column(db.String(200))

    phone = db.Column(db.String(100))

    address = db.Column(db.String(300))


class CashSale(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    product_name = db.Column(db.String(200))

    price = db.Column(db.Float)

    quantity = db.Column(db.Integer)

    total = db.Column(db.Float)

    date = db.Column(db.String(100))


class LendSale(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    customer_name = db.Column(db.String(200))

    father_name = db.Column(db.String(200))

    customer_code = db.Column(db.String(100))

    department = db.Column(db.String(200))

    product_name = db.Column(db.String(200))

    quantity = db.Column(db.Integer)

    total = db.Column(db.Float)

    date = db.Column(db.String(100))

# =========================================================
# DASHBOARD
# =========================================================

@app.route('/')
def dashboard():

    products = Product.query.all()

    customers = Customer.query.all()

    cash_sales = CashSale.query.all()

    lend_sales = LendSale.query.all()

    total_sale = sum([sale.total for sale in cash_sales])

    total_credit = sum([sale.total for sale in lend_sales])

    return render_template(

        'dashboard.html',

        total_products=len(products),

        total_customers=len(customers),

        total_sale=total_sale,

        total_credit=total_credit,

        cash_sales=cash_sales,

        lend_sales=lend_sales

    )

# =========================================================
# PURCHASE
# =========================================================

@app.route('/purchase', methods=['GET', 'POST'])
def purchase():

    if request.method == 'POST':

        name = request.form['name']

        price = float(request.form['price'])

        quantity = int(request.form['quantity'])

        barcode_number = str(
            random.randint(1000000000,9999999999)
        )

        # =========================================
        # BARCODE IMAGE GENERATE
        # =========================================

        EAN = barcode.get_barcode_class('code128')

        ean = EAN(

            barcode_number,

            writer=ImageWriter()

        )

        ean.save(

            f"static/barcodes/{barcode_number}"

        )

        existing_product = Product.query.filter_by(

            name=name

        ).first()

        if existing_product:

            existing_product.quantity += quantity

            existing_product.price = price

        else:

            product = Product(

                name=name,

                price=price,

                quantity=quantity,

                barcode=barcode_number

            )

            db.session.add(product)

        db.session.commit()

        return redirect('/purchase')

    products = Product.query.all()

    return render_template(

        'purchase.html',

        products=products

    )

# =========================================================
# CASH SALE
# =========================================================

@app.route('/cash-sale', methods=['GET', 'POST'])
def cash_sale():

    if request.method == 'POST':

        product_name = request.form['product_name']

        quantity = int(request.form['quantity'])

        product = Product.query.filter(

            (Product.name == product_name) |

            (Product.barcode == product_name)

        ).first()

        if product:

            if product.quantity >= quantity:

                total = product.price * quantity

                product.quantity -= quantity

                sale = CashSale(

                    product_name=product.name,

                    price=product.price,

                    quantity=quantity,

                    total=total,

                    date=datetime.now().strftime(
                        '%d-%m-%Y %H:%M:%S'
                    )

                )

                db.session.add(sale)

                db.session.commit()

        return redirect('/cash-sale')

    products = Product.query.all()

    sales = CashSale.query.all()

    return render_template(

        'cash_sale.html',

        products=products,

        sales=sales

    )

# =========================================================
# LEND SALE
# =========================================================

@app.route('/lend-sale', methods=['GET', 'POST'])
def lend_sale():

    if request.method == 'POST':

        customer_code = request.form['customer_code']

        department = request.form['department']

        product_name = request.form['product_name']

        quantity = int(request.form['quantity'])

        customer = Customer.query.filter_by(

            customer_code=customer_code

        ).first()

        product = Product.query.filter_by(

            name=product_name

        ).first()

        if customer and product:

            if product.quantity >= quantity:

                total = product.price * quantity

                product.quantity -= quantity

                lend = LendSale(

                    customer_name=customer.name,

                    father_name=customer.father_name,

                    customer_code=customer_code,

                    department=department,

                    product_name=product_name,

                    quantity=quantity,

                    total=total,

                    date=datetime.now().strftime(
                        '%d-%m-%Y %H:%M:%S'
                    )

                )

                db.session.add(lend)

                db.session.commit()

        return redirect('/lend-sale')

    products = Product.query.all()

    lends = LendSale.query.all()

    customers = Customer.query.all()

    return render_template(

        'lend_sale.html',

        products=products,

        lends=lends,

        customers=customers

    )

# =========================================================
# CUSTOMERS
# =========================================================

@app.route('/customers', methods=['GET', 'POST'])
def customers():

    if request.method == 'POST':

        customer = Customer(

            name=request.form['name'],

            father_name=request.form['father_name'],

            customer_code=request.form['customer_code'],

            department=request.form['department'],

            phone=request.form['phone'],

            address=request.form['address']

        )

        db.session.add(customer)

        db.session.commit()

        return redirect('/customers')

    customers = Customer.query.all()

    return render_template(

        'customers.html',

        customers=customers

    )

# =========================================================
# CUSTOMER BILL
# =========================================================

@app.route('/customer-bill/<customer_code>')
def customer_bill(customer_code):

    customer = Customer.query.filter_by(

        customer_code=customer_code

    ).first()

    bills = LendSale.query.filter_by(

        customer_code=customer_code

    ).all()

    total_bill = sum([bill.total for bill in bills])

    return render_template(

        'customer_bill.html',

        customer=customer,

        bills=bills,

        total_bill=total_bill

    )

# =========================================================
# RECORDS
# =========================================================

@app.route('/records')
def records():

    cash_sales = CashSale.query.all()

    lend_sales = LendSale.query.all()

    return render_template(

        'records.html',

        cash_sales=cash_sales,

        lend_sales=lend_sales

    )

# =========================================================
# CHARTS
# =========================================================

@app.route('/sales-chart')
def sales_chart():

    cash_sales = CashSale.query.all()

    return render_template(

        'chart.html',

        cash_sales=cash_sales

    )

# =========================================================
# INVOICE
# =========================================================

@app.route('/invoice/<int:id>')
def invoice(id):

    sale = CashSale.query.get(id)

    return render_template(

        'invoice.html',

        sale=sale

    )

# =========================================================
# PDF REPORT
# =========================================================

@app.route('/download-report')
def download_report():

    pdf = canvas.Canvas(

        "static/report.pdf"

    )

    pdf.drawString(

        100,

        800,

        "STORE SALES REPORT"

    )

    sales = CashSale.query.all()

    y = 760

    for sale in sales:

        pdf.drawString(

            50,

            y,

            f"{sale.product_name} | Qty:{sale.quantity} | Total:{sale.total}"

        )

        y -= 20

    pdf.save()

    return redirect('/static/report.pdf')

# =========================================================
# DELETE PRODUCT
# =========================================================

@app.route('/delete-product/<int:id>')
def delete_product(id):

    product = Product.query.get(id)

    db.session.delete(product)

    db.session.commit()

    return redirect('/purchase')

# =========================================================
# DELETE CASH SALE
# =========================================================

@app.route('/delete-cash-sale/<int:id>')
def delete_cash_sale(id):

    sale = CashSale.query.get(id)

    db.session.delete(sale)

    db.session.commit()

    return redirect('/records')

# =========================================================
# DELETE LEND SALE
# =========================================================

@app.route('/delete-lend-sale/<int:id>')
def delete_lend_sale(id):

    lend = LendSale.query.get(id)

    db.session.delete(lend)

    db.session.commit()

    return redirect('/records')

# =========================================================
# RUN APP
# =========================================================

if __name__ == '__main__':

    os.makedirs(
        'static/barcodes',
        exist_ok=True
    )

    with app.app_context():

        db.create_all()

    app.run(

        debug=True,

        host='0.0.0.0',
        port=5000

    )