import sys;from umcp import *;pin()
for n in sys.argv[1].split(','):
    c=open('cap2.cs').read().replace('@N@',n).replace('@SS@',sys.argv[4] if len(sys.argv)>4 else '3').replace('@ROWS@',sys.argv[3]).replace('@V@',sys.argv[2]);print(call('execute_code',dict(action='execute',code=c))[:600].replace('\\n','\n'))
