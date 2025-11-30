from uuid import uuid4
import csv
import re
import pdfplumber
from chromadb import PersistentClient
from chromadb.utils import embedding_functions
import hashlib

# Set up ChromaDB and embedding model
client = PersistentClient(path="./chroma_rich")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-base-en-v1.5"
)
collection = client.get_or_create_collection(
    name="midland_detailed",
    embedding_function=embedding_func
)

# Define the missing chunk manually

# missing_chunk_text = """
# This chunk contains the official government Excise Duty rates and charges and fees as per SRO-159-2025-287-July-2025, covering services 
# rendered by banks and financial institutions based on account balance tiers, as well as charges applicable to 
# domestic and international airline ticket issuance. Rates vary by balance slab and destination region.

# Excise Duty SRO-159-2025-287-July-2025:

# Service Code  Description of Services                       Rate of Duty
# (l)
# E 032.00
#               Services Rendered by Bank or Financial
#               lnstitute-
#               (a) In cases where the balance, whether        Nil
#               credit or debit, does not exceed
#               Taka One lakh at any time during a year
#               (b) ln cases where the balance, whether        Taka one hundred fifty Per account per Year.
#               credit or debit, exceeds Taka One
#               lakh but does not exceed Taka Five
#               lakh, at time duri a year.
#               (c) In cases where the balance, whether        Taka five hundred per account per year.
#               credit or debit, exceeds Taka Five
#               lakh but does not exceed Taka Ten
#               lak at an time durin year
#               (d) ln cases where the balance, whether        Taka three thousand Per  account Per Year
#               credit or debit, exceeds Taka Ten
#               lakh but does not exceed Taka FiftY
#               lakh. at an time durin a year
#               (e) In cases where the balance, whether        Taka five thousand per account per year.
#               credit or debit, exceeds Taka FiftY
#               lakh but does not exceed Taka One
#               crore, at time duri a year.
#               (f) In cases where the balance, whether        Taka ten thousand per account per year
#               credit or debit, exceeds Taka One
#               crore but does not exceed Taka
#               Two crore, at any time during a year
#               (g)In cases where the balance, whether         Taka twenty thousand Per account Per Year.
#               credit or debit, exceeds Taka Two
#               crore but does not exceed Taka Five
#               crore at an time durin a year.
#               (h)Iniases where the balance, whether
#               credit or debit, exceeds Taka Five crore
#               at any time during a year.                     Taka fifty thousand Per account Per Year.

# E 033.00      Services Rendered bY Airline -                 Taka Five hundred
#               (a) Services rendered bY airline
#               through issuing a domestic "Airline
#               Ticket per seat" for single joumey,
#               which may involve one or more
#               stops over on is waY to ultimate
#               at of destination
#               (b)Services rendered bY a                       (i) For SAARC countries Taka five hundred (ii) For other countries of Asia Taka two thousand (iii) For Europe, USA and rest of the world Taka three thousand
#               through issuing an intemational
#               "Airline Ticket per seat" for single
#               journey. which maY involve a
#               connecting flight from a domestic
#               airport
#               (c)Foreign national of DiPlomatic                NIL
#               class, showing his/her diPlomatic
#               passport at the Airline Ticket
#               counter and check-in counter.
# """
    
# missing_chunk_id = "ExciseDutySRO" + hashlib.md5(missing_chunk_text.encode()).hexdigest()[:10]  # or use the original chunk_id if not duplicated
    
# collection.add(
#     documents=[missing_chunk_text],
#     metadatas=[{
#         "source"      :"https://www.midlandbankbd.net/wp-content/uploads/2025/07/Excise-duty-SRO-159-2025-287-July-2025.pdf",
#         "product_name": "Government Excise Duty charges for Banking & Airline Services as per SRO-159-2025",
#         "product_name": "Excise Duty SRO-159-2025",
#         "category": "Excise Duty charges and fees",
#         "section": "Excise Duty charges and fees – Banking & Airline Services",
#         "charge_type": "Excise duty charges for Account Balance Slabs, Airline Ticket Charges"




#     }],
#     ids=[missing_chunk_id]
# )

# print(f"✅ Added missing chunk to ChromaDB with ID: {missing_chunk_id}")


# updated_text = """
# Bills Collection – Branch Details Branch Name: Banani Branch Branch Code: 0002 Branch Address: Nilufar Heights, B 52, (1st Floor) Kemal Ataturk Avenue, Banani, Dhaka Division: Dhaka Branch Email: banani.branch@midlandbankbd.net Branch PABX: +(88) 096 66 410 902 +(88) 096 11 410 902 Branch FAX: 880-2-9566181 Branch Zone: Urban Branch Manager: Mostofa Maynul Hasan; mostofa.maynul@midlandbankbd.net Customer Service Manager: Alvin Rossy Sarkar; alvin.rossy@midlandbankbd.net Transaction Hour: 10:00 AM - 04:00 PM (Saturday 10:00AM - 01:00PM) Services AvailableATM ServiceLocker ServiceSaturday BankingInstant Mobile Recharge facility (Prepaid & Postpaid) using midland online at free of cost. Bills CollectionWASA Bill CollectionDESCO Bill CollectionDPDC Bill CollectionBRTA Bill Collection
# """

# collection.add(
#     ids=["6ada430a569cd668807973dc5c506119ba5b3b9f51d34c18268ff543443ad509"],  # reuse or generate new
#     documents=[updated_text],
#     metadatas=[{
#         "section": "Bills Collection",
#         "category": "contact",
#         "url": "https://www.midlandbankbd.net/branches/", 
#         "chunk_index": 0
#     }]
# )


import hashlib
from datetime import datetime

target_url = "https://www.midlandbankbd.net/deposit-rates/"

# Example chunk text
chunk_text = """
Deposit rates - MDB Gift Cheque

Changes in Interest Rate on Deposit effective from October 19, 2025.

Duration	Amount	    Interest Rate
3 Months	Any Amount	4.25%
6 Months	Any Amount	4.75%

"""        

chunk_index = 33  # first chunk from this page
chunk_id = hashlib.sha256(f"{target_url}_{chunk_index}".encode()).hexdigest()

collection.add(
    ids=[chunk_id],
    documents=[chunk_text],
    metadatas=[{
        "url": target_url,
        "section": "MDB Gift Cheque",
        "category": "deposit rates",
        "chunk_index": chunk_index,
        "scraped_at": datetime.now().isoformat(),
        "title": "Deposit Rates – Midland Bank PLC."
    }]
)

print(f"✅ Added chunk {chunk_index} with ID {chunk_id}")
