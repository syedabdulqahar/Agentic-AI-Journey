import asyncio
import json
import logging
import sys
from dataclasses import dataclass,field
import os
import httpx
from dotenv import load_dotenv
load_dotenv()

#Configuration of environment variable 
API_KEY=os.getenv("LLM_API_KEY")
BASE_URL=os.getenv("LLM_BASE_URL")
MODEL=os.getenv("LLM_MODEL")
PRICE_IN =float(os.getenv("PRICE_PER_1K_INPUT","0"))
PRICE_OUT =float(os.getenv("PRICE_PER_1K_OUTPUT","0"))