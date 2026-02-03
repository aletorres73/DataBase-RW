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
            print("In firebase init: ",e)
    
    def addDocumentInCollection(self, collection: str, document:str , data):
        try:
            documentId = document.split('.')[0]
            if documentId != "nan":
                self.db.collection(collection).document(documentId).set(dict(data), merge=True)
        except Exception as e:
            print("In firebaase addDocumentInCollection: ",e)

    def updateDocumentInCollection(self, collection:str | None="", document :str | None="", data=dict() ):
        try:
            self.db.collection(collection).document(document).update(data)
        except Exception as e:
            print("In firebase updateDocumentInCollection: ",e)

    def delleteDocumentInCollection(self, collection:str | None="", document :str | None="" ):
        self.db.collection(collection).document(document).delete()

    def getAllDocumentsInCollection(self, collection: str):
        try:
            docs = self.db.collection(collection).stream()
            data = dict()
            for doc in docs:
                data[doc.id] = doc.to_dict()
            return data
        except Exception as e:
            print("In firebase getCollectionData: ",e)
            return dict()
