from things import *
D={}
def house(n,form,why,inside):
    def w(f):D[n]=dict(f=f,form=form,why=why,inside=inside);return f
    return w
