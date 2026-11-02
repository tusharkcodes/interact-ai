from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    HTTPException
)
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.shopify_auth import get_shop_from_id_token
from app.routers.documents.text_extraction import extract_text
from app.routers.documents.text_cleaning import clean_extracted_data
from app.routers.documents.chunking import chunking
from app.routers.documents.embedding import generate_embeddings
from app.routers.documents.qdrant_storage import store_embeddings
from starlette.concurrency import run_in_threadpool


router = APIRouter()

@router.post("/upload-data")
async def upload_kb_data(shop: str = Depends(get_shop_from_id_token), 
                        db: Session = Depends(get_db), 
                        file: UploadFile = File(...),
                        name: str = Form(...)):

    print(f"Shop: {shop.shop_domain}")
    print(f"Uploaded file: {file.filename}")

    upload_dir = Path("temp_uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / f"{uuid4()}_{Path(file.filename).name}"

    try:
        content = await file.read()
        file_path.write_bytes(content)

        # 1. Text extraction
        extracted_data = extract_text(str(file_path))
         
        # 2. Data Cleaning
        
        clean_data = clean_extracted_data(extracted_data)

        document_id = str(uuid4())

        # 3. Semantic chunking
        chunks = chunking(
            cleaned_data=clean_data,
            shop_id=shop.shop_domain,
            document_id=document_id,
            knowledge_base_id=1
        )

        print("This is the current chungks: ", chunks[12])

        # 3. Generate embeddings
        embedded_chunks = await run_in_threadpool(
            generate_embeddings,
            chunks
        )

        print(f"Embeddings generated: {len(embedded_chunks)}")

        # 4. Store embeddings in Qdrant
        stored_count = await run_in_threadpool(
            store_embeddings,
            embedded_chunks
        )

        print(f"Chunks stored in Qdrant: {stored_count}")

    finally:
        if file_path.exists():
            file_path.unlink()
        await file.close()



    return {"message": "Data uploaded successfully."}
