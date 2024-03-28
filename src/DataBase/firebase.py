import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
import os


class firebase():
    def __init__(self,auth) -> None:
        try:
            self.cred = credentials.Certificate(auth)
            self.app = firebase_admin.initialize_app(self.cred)
            self.db = firestore.client()
        except Exception as e:
            print("In firebase: ",e)
    
    def addDocumentInCollection(self, collection:str | None=None, document :str | None=None, data=None):
        # if collection == None or document == None or data == None:
        #     print("Error en la carga de datos, es necesario todos los argumentos en addDocumentInCollection\n")
        #     return
        try:
            self.db.collection(collection).document(document).set(dict(data))
        except Exception as e:
            print("Firebase: ",e)

    def delleteDocumentInCollection(self, collection:str | None="", document :str | None="" ):
        self.db.collection(collection).document(document).delete()
