-- Page-level embeddings for staff chat reference grounding (issue 2829). Idempotent.
-- One row per extracted document page and embedding model; the vector is base64 float32 text.
-- Public reference text only: no case facts, prompts or credentials are stored.
-- tools/index-page-embeddings.py creates the same table and fills it.
IF OBJECT_ID(N'reg_page_embedding', N'U') IS NULL CREATE TABLE reg_page_embedding (provision_id VARCHAR(140) NOT NULL, model VARCHAR(100) NOT NULL, source_id VARCHAR(100) NOT NULL, version INT NOT NULL, page INT NOT NULL, text_hash CHAR(64) NOT NULL, vector NVARCHAR(MAX) NOT NULL, CONSTRAINT pk_reg_page_embedding PRIMARY KEY (provision_id, model));
GO
