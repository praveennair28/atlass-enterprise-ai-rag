"""
from app.config import settings

print("Settings:", settings().aws_region)
""""
"""
import os, time
from dotenv import load_dotenv
from pinecone import Pinecone, SchemaBuilder

load_dotenv()
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

schema = (
    SchemaBuilder()
      .add_string_field("chunk_text", full_text_search={"language": "en"}, embed={})
      .build()
)
if not pc.indexes.exists(name="quickstart"):
    pc.indexes.create(name="quickstart", schema=schema)

while not pc.indexes.describe(name="quickstart").status.ready:
    time.sleep(2)

index = pc.index(name="quickstart")

"""
