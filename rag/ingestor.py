# import os
# from langchain_community.document_loaders import PyPDFLoader, TextLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_chroma import Chroma
# from rag.embedder import get_embedder
# from config.logger import get_logger

# logger = get_logger("ingestor")

# CHROMA_PATH = "./chroma_store"

# def ingest_documents(folder_path: str = "./data/sample_docs"):
#     logger.info(f"Starting ingestion from: {folder_path}")
#     documents = []

#     if not os.path.exists(folder_path):
#         logger.error(f"Folder not found: {folder_path}")
#         return None

#     for filename in os.listdir(folder_path):
#         filepath = os.path.join(folder_path, filename)

#         if filename.endswith(".pdf"):
#             logger.debug(f"Loading PDF: {filename}")
#             loader = PyPDFLoader(filepath)
#         elif filename.endswith(".txt"):
#             logger.debug(f"Loading TXT: {filename}")
#             loader = TextLoader(filepath)
#         else:
#             logger.debug(f"Skipping unsupported file: {filename}")
#             continue

#         try:
#             docs = loader.load()
#             documents.extend(docs)
#             logger.debug(f"Loaded {len(docs)} pages from {filename}")
#         except Exception as e:
#             logger.error(f"Failed to load {filename}: {str(e)}", exc_info=True)
#             continue

#     if not documents:
#         logger.warning("No documents found or loaded — nothing ingested")
#         return None

#     logger.debug(f"Total documents loaded: {len(documents)}")

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=50
#     )
#     chunks = splitter.split_documents(documents)
#     logger.debug(f"Split into {len(chunks)} chunks")

#     try:
#         embedder = get_embedder()
#         logger.debug("Embedder loaded, generating vectors...")

#         vectorstore = Chroma.from_documents(
#             documents=chunks,
#             embedding=embedder,
#             persist_directory=CHROMA_PATH
#         )

#         logger.info(
#             f"Ingestion complete — {len(chunks)} chunks stored in ChromaDB"
#         )
#         return vectorstore

#     except Exception as e:
#         logger.error(f"ChromaDB storage failed: {str(e)}", exc_info=True)
#         raise




import os
import re
from collections import Counter
from statistics import mean, stdev
import pdfplumber
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.document_loaders import TextLoader
from rag.embedder import get_embedder
from config.logger import get_logger

logger = get_logger("ingestor")
CHROMA_PATH = "./chroma_store"


# ─────────────────────────────────────────
# LAYER 1: STATISTICAL NOISE DETECTION
# Works on ANY document — no hardcoding
# Lines appearing on >50% of pages = noise
# ─────────────────────────────────────────

def detect_noise_lines(all_page_texts: list[str]) -> set[str]:
    total_pages = len(all_page_texts)
    if total_pages < 3:
        return set()

    line_page_count = Counter()

    for text in all_page_texts:
        seen_on_this_page = set()
        for line in text.split('\n'):
            line = line.strip()
            if len(line) < 3 or len(line) > 120:
                continue
            normalized = re.sub(r'\d+', '#', line)
            if normalized not in seen_on_this_page:
                line_page_count[normalized] += 1
                seen_on_this_page.add(normalized)

    threshold = total_pages * 0.4
    noise = {
        line for line, count in line_page_count.items()
        if count >= threshold
    }

    logger.info(
        f"Detected {len(noise)} noise patterns "
        f"from {total_pages} pages"
    )
    logger.debug(f"Noise patterns: {list(noise)[:5]}...")
    return noise


def clean_text(text: str, noise_lines: set[str]) -> str:
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        normalized = re.sub(r'\d+', '#', stripped)
        if normalized in noise_lines:
            continue
        cleaned.append(stripped)
    result = '\n'.join(cleaned)
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result.strip()


# ─────────────────────────────────────────
# LAYER 2: CONTENT-AWARE PAGE CLASSIFICATION
# No hardcoded keywords — uses structural
# signals that work across document types
# ─────────────────────────────────────────

def classify_page(page, text: str) -> str:
    if not text or len(text.strip()) < 30:
        return 'empty'

    tables = []
    try:
        tables = page.extract_tables() or []
    except Exception:
        pass

    significant_tables = [
        t for t in tables
        if t and len(t) > 2 and
        any(len([c for c in row if c and str(c).strip()]) > 2
            for row in t)
    ]

    lines = [l.strip() for l in text.split('\n') if l.strip()]
    total_lines = len(lines)

    if total_lines == 0:
        return 'empty'

    # Structural signals — work for any document
    numeric_ratio = sum(
        1 for l in lines
        if re.search(r'\d', l)
    ) / total_lines

    short_lines = sum(
        1 for l in lines if len(l) < 40
    ) / total_lines

    separator_count = sum(
        1 for l in lines
        if re.match(r'^[-|_=]{3,}', l)
    )

    pipe_lines = sum(
        1 for l in lines if '|' in l
    )

    has_significant_table = len(significant_tables) > 0
    is_data_heavy = numeric_ratio > 0.5 and total_lines > 5
    is_list_like = short_lines > 0.6 and total_lines > 4

    # Decision logic — purely structural
    if has_significant_table and is_data_heavy:
        return 'table'

    if has_significant_table:
        return 'mixed'

    if pipe_lines > 3 or separator_count > 3:
        return 'table'

    if is_list_like and not is_data_heavy:
        return 'list'

    return 'narrative'


# ─────────────────────────────────────────
# LAYER 3: CONTENT-SPECIFIC EXTRACTION
# ─────────────────────────────────────────

def extract_table_structured(
    page, text: str
) -> list[str]:
    results = []

    try:
        tables = page.extract_tables()
        for table in (tables or []):
            if not table or len(table) < 2:
                continue
            header = table[0]
            header_clean = [
                str(h).strip() if h else f'col_{i}'
                for i, h in enumerate(header)
            ]
            rows_text = []
            for row in table[1:]:
                if not any(
                    c and str(c).strip() for c in row
                ):
                    continue
                pairs = []
                for h, c in zip(header_clean, row):
                    val = str(c).strip() if c else ''
                    if val and h:
                        pairs.append(f"{h}: {val}")
                if pairs:
                    rows_text.append(' | '.join(pairs))
            if rows_text:
                table_str = (
                    "Table headers: " +
                    ', '.join(
                        h for h in header_clean if h
                    ) +
                    "\n" +
                    '\n'.join(rows_text)
                )
                results.append(table_str)
    except Exception as e:
        logger.warning(f"Table extraction failed: {e}")

    if not results and text:
        results.append(text)

    return results


def extract_narrative(text: str) -> str:
    paragraphs = re.split(r'\n{2,}', text)
    clean_paragraphs = []
    for p in paragraphs:
        p = p.strip()
        if len(p) < 20:
            continue
        p = re.sub(r'\n(?=[a-z])', ' ', p)
        p = re.sub(r'\s+', ' ', p)
        clean_paragraphs.append(p)
    return '\n\n'.join(clean_paragraphs)


def extract_list_content(text: str) -> str:
    lines = text.split('\n')
    result = []
    current_section = []
    for line in lines:
        line = line.strip()
        if not line:
            if current_section:
                result.append(' '.join(current_section))
                current_section = []
            continue
        if re.match(r'^[A-Z][^.!?]{5,50}$', line):
            if current_section:
                result.append(' '.join(current_section))
                current_section = []
            result.append(line)
        else:
            current_section.append(line)
    if current_section:
        result.append(' '.join(current_section))
    return '\n'.join(result)


# ─────────────────────────────────────────
# LAYER 4: ADAPTIVE CHUNK SIZING
# Based on content density — not fixed size
# ─────────────────────────────────────────

def compute_adaptive_chunk_size(
    documents: list[Document]
) -> dict:
    if not documents:
        return {
            'narrative': (600, 100),
            'table': (800, 50),
            'list': (500, 80),
            'mixed': (600, 80)
        }

    lengths = [len(d.page_content) for d in documents]
    avg_len = mean(lengths)
    std_len = stdev(lengths) if len(lengths) > 1 else 0

    logger.info(
        f"Content analysis — avg: {avg_len:.0f} chars, "
        f"std: {std_len:.0f}, docs: {len(documents)}"
    )

    # Adaptive sizing based on document density
    if avg_len > 2000:
        # Dense document — larger chunks preserve context
        base = 800
    elif avg_len > 1000:
        base = 600
    else:
        # Sparse — smaller chunks improve precision
        base = 400

    overlap = max(50, int(base * 0.15))

    return {
        'narrative': (base, overlap),
        'table': (min(base + 200, 1000), 30),
        'list': (max(base - 100, 300), overlap),
        'mixed': (base, overlap)
    }


def smart_chunk(
    documents: list[Document]
) -> list[Document]:
    chunk_config = compute_adaptive_chunk_size(documents)
    logger.info(f"Adaptive chunk config: {chunk_config}")

    splitters = {}
    for content_type, (size, overlap) in chunk_config.items():
        splitters[content_type] = RecursiveCharacterTextSplitter(
            chunk_size=size,
            chunk_overlap=overlap,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
            length_function=len,
            keep_separator=True
        )

    chunks = []
    skipped = 0

    for doc in documents:
        content_type = doc.metadata.get(
            "content_type", "narrative"
        )
        splitter = splitters.get(
            content_type,
            splitters['narrative']
        )

        try:
            split_docs = splitter.split_documents([doc])
            for chunk in split_docs:
                text = chunk.page_content.strip()
                if len(text) < 30:
                    skipped += 1
                    continue
                chunk.page_content = text
                chunk.metadata["char_count"] = len(text)
                chunk.metadata["word_count"] = len(
                    text.split()
                )
                chunks.append(chunk)
        except Exception as e:
            logger.error(f"Chunking failed: {e}")
            chunks.append(doc)

    logger.info(
        f"Smart chunking: {len(documents)} docs → "
        f"{len(chunks)} chunks "
        f"({skipped} too-short skipped)"
    )
    return chunks


# ─────────────────────────────────────────
# MAIN PDF LOADER — FULL PIPELINE
# ─────────────────────────────────────────

def load_pdf_advanced(filepath: str) -> list[Document]:
    documents = []
    filename = os.path.basename(filepath)

    with pdfplumber.open(filepath) as pdf:
        total_pages = len(pdf.pages)
        logger.info(
            f"Processing: {filename} ({total_pages} pages)"
        )

        # Pass 1 — extract raw text from all pages
        raw_texts = []
        for page in pdf.pages:
            try:
                text = page.extract_text(
                    x_tolerance=3,
                    y_tolerance=3,
                    layout=True,
                    x_density=7.25,
                    y_density=13
                ) or ''
                raw_texts.append(text)
            except Exception:
                raw_texts.append('')

        # Detect noise from full document context
        noise_lines = detect_noise_lines(raw_texts)

        # Pass 2 — extract with noise removal
        for page_num, (page, raw_text) in enumerate(
            zip(pdf.pages, raw_texts)
        ):
            try:
                if not raw_text or len(raw_text.strip()) < 30:
                    continue

                text = clean_text(raw_text, noise_lines)

                if len(text.strip()) < 30:
                    logger.debug(
                        f"  Page {page_num+1}: empty after cleaning"
                    )
                    continue

                page_type = classify_page(page, text)

                base_meta = {
                    "source": filepath,
                    "filename": filename,
                    "page": page_num + 1,
                    "total_pages": total_pages,
                    "page_type": page_type
                }

                if page_type == 'table':
                    table_chunks = extract_table_structured(
                        page, text
                    )
                    for chunk in table_chunks:
                        if chunk.strip():
                            documents.append(Document(
                                page_content=chunk,
                                metadata={
                                    **base_meta,
                                    "content_type": "table"
                                }
                            ))

                elif page_type == 'mixed':
                    table_chunks = extract_table_structured(
                        page, text
                    )
                    for chunk in table_chunks:
                        if chunk.strip():
                            documents.append(Document(
                                page_content=chunk,
                                metadata={
                                    **base_meta,
                                    "content_type": "table"
                                }
                            ))
                    narrative = extract_narrative(text)
                    if len(narrative.strip()) > 80:
                        documents.append(Document(
                            page_content=narrative,
                            metadata={
                                **base_meta,
                                "content_type": "narrative"
                            }
                        ))

                elif page_type == 'list':
                    list_text = extract_list_content(text)
                    if list_text.strip():
                        documents.append(Document(
                            page_content=list_text,
                            metadata={
                                **base_meta,
                                "content_type": "list"
                            }
                        ))

                else:
                    narrative = extract_narrative(text)
                    if narrative.strip():
                        documents.append(Document(
                            page_content=narrative,
                            metadata={
                                **base_meta,
                                "content_type": "narrative"
                            }
                        ))

                logger.debug(
                    f"  Page {page_num+1} "
                    f"[{page_type}]: "
                    f"{len(text)} chars"
                )

            except Exception as e:
                logger.error(
                    f"  Page {page_num+1} failed: {e}",
                    exc_info=True
                )
                continue

    logger.info(
        f"Extracted {len(documents)} segments "
        f"from {filename}"
    )
    return documents


# ─────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────

def ingest_documents(
    folder_path: str = "./data/sample_docs"
):
    logger.info(f"Ingestion started: {folder_path}")
    all_documents = []

    if not os.path.exists(folder_path):
        logger.error(f"Folder not found: {folder_path}")
        return None

    for filename in os.listdir(folder_path):
        filepath = os.path.join(folder_path, filename)
        try:
            if filename.endswith(".pdf"):
                docs = load_pdf_advanced(filepath)
                all_documents.extend(docs)

            elif filename.endswith(".txt"):
                loader = TextLoader(
                    filepath, encoding="utf-8"
                )
                docs = loader.load()
                for doc in docs:
                    doc.metadata.update({
                        "filename": filename,
                        "content_type": "narrative",
                        "page_type": "narrative"
                    })
                all_documents.extend(docs)
                logger.info(f"Loaded TXT: {filename}")

            else:
                logger.debug(f"Skipping: {filename}")

        except Exception as e:
            logger.error(
                f"Failed {filename}: {e}",
                exc_info=True
            )
            continue

    if not all_documents:
        logger.warning("No documents loaded")
        return None

    logger.info(
        f"Total segments before chunking: "
        f"{len(all_documents)}"
    )

    chunks = smart_chunk(all_documents)

    try:
        embedder = get_embedder()
        logger.info("Storing in ChromaDB...")

        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embedder,
            persist_directory=CHROMA_PATH
        )

        logger.info(
            f"Done — {len(chunks)} chunks stored"
        )
        return vectorstore

    except Exception as e:
        logger.error(
            f"ChromaDB failed: {e}",
            exc_info=True
        )
        raise