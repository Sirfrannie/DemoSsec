#!/bin/env python3

import pickle

with open("badpic.txt", "rb") as f:
    pickle.load(f)
