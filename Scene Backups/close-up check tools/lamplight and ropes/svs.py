import look,pickle,sys
m,a=sys.argv[1],int(sys.argv[2]);I,P=pickle.load(open('sv_%s.pkl'%m,'rb'));n=24
look.sheet(I[a*n:a*n+n],'V%s%d.jpg'%(m,a),70 if m=='in' else 50,6,cams=P[a*n:a*n+n])
