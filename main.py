from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
import pypdf
import base64
import io


app = FastAPI()

@app.post("/split-pdf")
async def split_pdf(file: UploadFile = File(...)):

    try:
        # Read the uploaded PDF file
        pdf_bytes = await file.read()
        pdf_reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
        page_count = len(pdf_reader.pages)
        pages_output = []

        # Loop through and extract each page
        for i in range(page_count):
            pdf_writer = pypdf.PdfWriter()
            pdf_writer.add_page(pdf_reader.pages[i])
            output_pdf_stream = io.BytesIO()
            pdf_writer.write(output_pdf_stream)

            # Convert the single page to base64 for n8n
            base64_page = base64.b64encode(output_pdf_stream.getvalue()).decode('utf-8')
            pages_output.append({
                "page_number": i + 1,
                "total_pages": page_count,
                "binary_data": base64_page,
                "file_name": f"page_{i+1}.pdf"
            })

        return JSONResponse(content={
            "status": "success", 
            "pages": pages_output
        })
    
    except Exception as e:
        return JSONResponse(status_code=500, content={
            "status": "error", 
            "message": str(e)
        }) 