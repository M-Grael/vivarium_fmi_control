import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from pathlib import Path
import os
import pandas as pd
import numpy as np

INPUT_FOLDER = Path(os.environ.get('INPUT'))

OUTPUT_LOCAL = Path(os.environ.get('OUTPUT_LOCAL'))
OUTPUT_DRIVE = Path(os.environ.get('OUTPUT_DRIVE'))
OUTPUTS_PATHS = [OUTPUT_LOCAL, OUTPUT_DRIVE]