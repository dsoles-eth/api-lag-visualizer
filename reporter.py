import os
import io
import html
import json
import logging
from typing import List, Dict, Any, Optional, Tuple, Union
from datetime import datetime
from dataclasses import dataclass, asdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import requests
import click

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LatencyMetric:
    endpoint: str
    latency_ms: float
    status_code: int
    timestamp: str
    success: bool

    def to_dict(self) -> Dict[str, Any]:
        return