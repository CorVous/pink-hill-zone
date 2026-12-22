import re,numpy as np
src=open('hr.py').read()
from hr import *
import hr
E_=None
for nm in ('EYE','E','O','eyes','sp','spots','P'):
    if hasattr(hr,nm): print(nm,type(getattr(hr,nm)),getattr(getattr(hr,nm),'shape',None))
