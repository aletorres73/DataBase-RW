import os
from dotenv import load_dotenv

load_dotenv()

ORDERS = os.environ.get('SHEET_ORDERS')
BUY_ORDERS = os.environ.get('SHEET_BUY_ORDERS')
CLIENTS = os.environ.get('SHEET_CLIENTS')
BILLING = os.environ.get('SHEET_BILLING')
PAYMENTS = os.environ.get('SHEET_PAYMENTS')

SHEET_CLIENTS = os.environ.get('SHEET_CLIENTS')

R_ORDERS = os.environ.get('R_ORDERS')
R_CLIENTS = os.environ.get('R_CLIENTS')
R_BUY_ORDERS = os.environ.get('R_BUY_ORDERS')
R_BILLING = os.environ.get('R_BILLING')
R_PAYMENTS = os.environ.get('R_PAYMENTS')

TEST_NEW_ORDERS = os.environ.get('TEST_NEW_ORDERS')
TEST_NEW_CLIENTS = os.environ.get('TEST_NEW_CLIENTS')
TEST_NEW_BUY_ORDERS = os.environ.get('TEST_NEW_BUY_ORDERS')
TEST_NEW_BILLING = os.environ.get('TEST_NEW_BILLING')
TEST_NEW_PAYMENTS = os.environ.get('TEST_NEW_PAYMENTS')

TEST_OLD_ORDERS = os.environ.get('TEST_OLD_ORDERS')
TEST_OLD_CLIENTS =os.environ.get('TEST_OLD_CLIENTS')
TEST_OLD_BUY_ORDERS = os.environ.get('TEST_OLD_BUY_ORDERS')
TEST_OLD_BILLING = os.environ.get('TEST_OLD_BILLING')
TEST_OLD_PAYMENTS = os.environ.get('TEST_OLD_PAYMENTS')

JSON_FILE = os.environ.get('JSON_FILE')
DOCUMENT = os.environ.get('DOCUMENT_NAME')

PATH_AUTH_FIREBASE = os.environ.get('PATH_AUTH_FIREBASE')