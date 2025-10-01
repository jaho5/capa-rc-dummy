#!/usr/bin/env python3
"""
Script to embed CAPA data from Excel into ChromaDB.
"""

import pandas as pd
import chromadb
from chromadb.config import Settings


def main():
    # Read Excel file
    print("Reading Excel file...")
    df = pd.read_excel("capa_data_with_long_descriptions.xlsx")
    print(f"Loaded {len(df)} records")

    # Initialize ChromaDB client
    print("\nInitializing ChromaDB...")
    client = chromadb.PersistentClient(path="./chroma_db")

    # Create or get collection
    collection_name = "capa_records"
    try:
        collection = client.get_collection(name=collection_name)
        print(f"Using existing collection: {collection_name}")
    except:
        collection = client.create_collection(
            name=collection_name,
            metadata={"description": "CAPA records from Excel"}
        )
        print(f"Created new collection: {collection_name}")

    # Prepare data for embedding
    print("\nPreparing documents for embedding...")
    documents = []
    metadatas = []
    ids = []

    for idx, row in df.iterrows():
        # Create a rich text document combining key fields
        doc_text = f"""CAPA ID: {row['CAPA_ID']}
Department: {row['Department']}
Issue Type: {row['Issue_Type']}
Severity: {row['Severity']}
Description: {row['Description']}
Root Cause: {row['Root_Cause']}
Corrective Action: {row['Corrective_Action']}
Preventive Action: {row['Preventive_Action']}
Owner: {row['Owner']}
Status: {row['Status']}"""

        documents.append(doc_text)

        # Store metadata
        metadata = {
            "capa_id": str(row['CAPA_ID']),
            "date_opened": str(row['Date_Opened']),
            "department": str(row['Department']),
            "issue_type": str(row['Issue_Type']),
            "severity": str(row['Severity']),
            "owner": str(row['Owner']),
            "status": str(row['Status'])
        }
        metadatas.append(metadata)
        ids.append(str(row['CAPA_ID']))

    # Add documents to ChromaDB
    print(f"\nEmbedding {len(documents)} documents into ChromaDB...")
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    print(f"\n✓ Successfully embedded {len(documents)} CAPA records")
    print(f"Collection count: {collection.count()}")
    print(f"\nChromaDB persisted to: ./chroma_db")


if __name__ == "__main__":
    main()
