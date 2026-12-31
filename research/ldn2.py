import json,re,warnings;warnings.filterwarnings('ignore')
src=open('ldn.py').read().replace('t0+510-mn','t0+580-mn');exec(src[:src.index("if __name__=='__main__'")])
g0=prop.go;X=sim(1,4.);X['d']=X.t.dt.date;J=json.load(open('/home/claude/report.json'));out={}
NYt={k:g0(1,cost=4.,keep=False,tgt=v) for k,v in(('2R',2),('5R',5))}
for k,Q in NYt.items():
    Q['d']=Q.t.dt.date
    for n in('bal','all'):
        L=X[X[n].notna()].groupby('d').agg(c=(n+'_c','sum'),dr=('dir','last'),op=(n+'_o','any'));q=Q.join(L,on='d')
        for e,m in(('2019-26',q.t.dt.year>=2019),('2005-18',q.t.dt.year<2019)):
            z=q[m];r=[]
            for lab,f in(('London up at 09:40',z.c>0),('London down at 09:40',z.c<=0),('no London trade',z.c.isna())): r.append([lab,int(f.sum()),float(z.net[f].mean()),float(z.net[f].sum())])
            same=z.op.fillna(False).astype(bool)&(z.dr==z.dir);opp=z.op.fillna(False).astype(bool)&(z.dr==-z.dir);r+=[['London still open, same side',int(same.sum()),float(z.net[same].mean()),float(z.net[same].sum())],['London still open, other side',int(opp.sum()),float(z.net[opp].mean()),float(z.net[opp].sum())]]
            out[f'{k}|{n}|{e}']=r;print(k,n,e,[[a[0].replace('London ',''),a[1],round(a[2],2),round(a[3],1)] for a in r])
J['L']['state']=out
import pickle,os
for f in('new','gap'):
    m=pickle.load(open(f'M_{f}.pkl','rb'));print(f,m.ix[0],m.ix[-1],m.n,'last close',m.C[-1])
u=pd.read_csv('/tmp/real/nasdaq.gz',compression='gzip',parse_dates=['timestamp']).set_index('timestamp').tz_localize('UTC')
print('own feed',u.index[0],u.index[-1],u.close.iloc[-1]);m=pickle.load(open('M_new.pkl','rb'))
for ts_ in('2026-11-30 15:00','2025-06-04 14:00'):
    a=pd.Timestamp(ts_,tz='UTC');i=m.ix.get_indexer([a.tz_convert(NYT)])[0];print(ts_,'M_new',m.C[i] if i>=0 else None,'own 1m +4',u.close.get(a+pd.Timedelta(minutes=4)),u.close.get(a))
json.dump(J,open('/home/claude/report.json','w'),default=float)
