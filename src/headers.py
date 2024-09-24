import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    def __init__(self):
        self.orders = os.environ.get('SHEET_ORDERS')
        self.buy_orders = os.environ.get('SHEET_BUY_ORDERS')
        self.clients = os.environ.get('SHEET_CLIENTS')
        self.billing = os.environ.get('SHEET_BILLING')
        self.payments = os.environ.get('SHEET_PAYMENTS')
        self.sheet_clients = os.environ.get('SHEET_CLIENTS')
        self.r_orders = os.environ.get('R_ORDERS')
        self.r_clients = os.environ.get('R_CLIENTS')
        self.r_buy_orders = os.environ.get('R_BUY_ORDERS')
        self.r_billing = os.environ.get('R_BILLING')
        self.r_payments = os.environ.get('R_PAYMENTS')
        self.test_new_orders = os.environ.get('TEST_NEW_ORDERS')
        self.test_new_clients = os.environ.get('TEST_NEW_CLIENTS')
        self.test_new_buy_orders = os.environ.get('TEST_NEW_BUY_ORDERS')
        self.test_new_billing = os.environ.get('TEST_NEW_BILLING')
        self.test_new_payments = os.environ.get('TEST_NEW_PAYMENTS')
        self.test_old_orders = os.environ.get('TEST_OLD_ORDERS')
        self.test_old_clients = os.environ.get('TEST_OLD_CLIENTS')
        self.test_old_buy_orders = os.environ.get('TEST_OLD_BUY_ORDERS')
        self.test_old_billing = os.environ.get('TEST_OLD_BILLING')
        self.test_old_payments = os.environ.get('TEST_OLD_PAYMENTS')
        self.json_file = os.environ.get('JSON_FILE')
        self.document = os.environ.get('DOCUMENT_NAME')
        self.path_auth_firebase = os.environ.get('PATH_AUTH_FIREBASE')