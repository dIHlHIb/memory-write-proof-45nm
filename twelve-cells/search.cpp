// Untrusted proposal engine. Every number that matters is recomputed from
// integer boxes by check.py and the separate interval library.
#include "finger.hpp"
#include <map>
#include <cstdint>
#include <vector>
using namespace std;
using Quad=array<int,4>;
using Pair=array<int,2>;
using Z=long long;
static map<Pair,Finger<double>> modelBank;
struct Memo {
    uint64_t key=0;
    Pins<double> value;
};
static vector<Memo> table;
extern "C" void resetSearch(){table.clear();modelBank.clear();}
static const Pins<double>& sample(int pm,int t,int d,int g,int b) {
    uint64_t key=((((uint64_t(1+pm)*128+t)*8192+(d+3000))*8192+(g+3000))*8192+(b+3000));
    auto& e=table[(key*11400714819323198485ull)>>(64-19)];
    if(e.key!=key){
        auto& f=modelBank.try_emplace({pm,t},pm,t).first->second;
        e.value=f.eval(d*.001,g*.001,b*.001,d<b);
        e.key=key;
    }
    return e.value;
}
int guess(int p,int j,int s,bool q,Pair temp,Pair D,Pair G,Pair B){
    double best=-INFINITY;
    for(int i=0;i<=int(temp[0]!=temp[1]);i++)
    for(int h=0;h<=int(D[0]!=D[1]);h++)
    for(int k=0;k<=int(G[0]!=G[1]);k++)
    for(int l=0;l<=int(B[0]!=B[1]);l++){
        auto& z=sample(p,temp[i],D[h],G[k],B[l]);
        best=max(best,s*(q?z.q[j]:-z.i[j]));
    }
    if(!(abs(best)<500))throw Split{};
    return int(ceil(1e6*best));
}
Z up(Z a,Z b){return a<=0?a/b:(a+b-1)/b;}
struct Face {int cut,proj; Z end,rate;};
struct Search {
    int n,p,a,low,high,rise,fall,v,V,L,H,dt,parts,qp,ip;
    Pair temp,word;
    bool bad,reuse=false;
    int dur=0;
    Quad g;
    array<Z,4> k,peak;
    int *out,used=0;
    Search(const int* in,bool loss,int *o):
        n(in[0]),p(in[1]),a(in[2]),low(loss?in[4]:in[3]),high(in[4]),
        rise(in[5]*1000),fall(in[6]*1000),v(in[7]),V(in[8]),L(in[11]),H(in[12]),
        dt(in[13]),parts(in[14]),qp(in[15]),ip(in[16]),temp{in[9],in[10]},
        word{0,0},bad(loss),out(o) {
        g={V,V,(bad?0:5)-v,(bad?0:5)-v};
        for(int i=0;i<4;i++)k[i]=Q(i,-g[i^2],g[i],true);
    }
    Pair inv(Pair h){return {v-h[1],V-h[0]};}
    Z total(int i,int lo,int hi,bool q,int orient=1){
        Pair r[]={{-g[2],g[0]},{-g[3],g[1]}};
        int u=i&1;
        r[u]=i>=2?Pair{-hi,-lo}:Pair{lo,hi};
        int sign=orient*(i<2?1:-1)*(1-2*u);
        Pair x=r[0],y=inv(r[1]),px=inv(x),py=r[1];
        auto term=[&](int pm,int pin,int side,Pair d,Pair gate,Pair b)->Z{
            int l=L,h=H;
            if(bad)l=h=side?H:L;
            if(pm){swap(l,h);l=-l;h=-h;}
            int count=q&&h>l?parts:1,sg=sign*(1-2*pm);
            int c=count==1?0:sg*(pin==0?-180:pin==1?550:-200);
            int pad=q?qp:pin==1?7:dur?ip:min(ip,350);
            Z z=-1000000000;
            for(int j=0;j<count;j++){
                int l0=l+(h-l)*j/count,h0=l+(h-l)*(j+1)/count;
                Z r=guess(pm,pin,sg,q,temp,d,{gate[0]+l0,gate[1]+h0},b);
                z=max(z,r+pad-min(c*l0,c*h0));
            }
            return z;
        };
        // Index pin 0 at this side's inverter and pin 1 at its opposite.
        int j=u;
        Pair drain=reuse?Pair{0,V}:u?Pair{v,V}:Pair{0,0};
        return n*(term(0,j,0,x,y,{0,0})+term(0,1-j,1,y,x,{0,0}))
             + p*(term(1,j,0,px,py,{0,0})+term(1,1-j,1,py,px,{0,0}))
             + a*term(0,2,0,drain,word,u?y:x);
    }
    Z norm(int i,int u,Z d,bool top){
        int b=(((i&1)?16:13)*(n+p)+5*a+5)/10;
        int c=((d>=1000LL*b*u)==top)?low:high;
        Z r=(1000LL*c*u+d)*32;
        return top?up(r,c+b):-up(-r,c+b);
    }
    Z Q(int i,int l,int h,bool top){
        Z offset=((i&1)?1000000:375000)*(n+p);
        int sign=top?1:-1;
        return norm(i,top?h:l,sign*total(i,l,h,true,sign)+(i<2?offset:-offset),top);
    }
    Z rate(int i,int m){return norm(i,0,total(i,m,g[i],false),true);}
    int level(int i,Z threshold,int h,bool wall){
        int lo=-g[i^2],hi=h;
        while(lo<hi){
            int m=lo+(hi-lo)/2;
            if(Q(i,m,wall?m:h,false)>threshold)hi=m;
            else lo=m+1;
        }
        return lo;
    }
    Face move(int i,int m,bool project){
        int low=-g[i^2],j=i^1,old=g[j];
        Z start=k[i];
        if(project){
            g[i^2]=-m;
            g[j]=level(j,peak[j],old,false);
            g[i^2]=-low;
        }
        Z r=rate(i,m),cost=up(r*dur,1000);
        int proj=g[j];
        g[j]=old;
        Z end=start+cost;
        if(m>low)end=max(end,Q(i,low,m,true)+max(0LL,cost));
        return {m,proj,end,r};
    }
    Face best(int i){
        int l=-g[i^2],h=g[i],u=l;
        if(!dur){
            while(u<h){
                int m=u+(h-u)/2;
                if(rate(i,m)<=0)h=m;
                else u=m+1;
            }
            return move(i,u,false);
        }
        while(u<h){
            int m=u+(h-u+1)/2;
            if(Q(i,l,m,true)<=k[i]+min(0LL,up(rate(i,m)*dur,1000)))u=m;
            else h=m-1;
        }
        Face r=move(i,u,false),b=move(i,min(g[i],u+1),false);
        return r.end<=b.end?r:b;
    }
    void step(Pair w,int duration,bool freeData=false){
        word=w;dur=duration;reuse=freeData;
        Quad before=g;
        for(auto& h:g)h+=dur?7:25;
        for(int rep=0;rep<20;rep++){
            for(int h:g)if(h>1450)throw Split{};
            Face f[4];
            for(int i=0;i<4;i++){
                f[i]=best(i);
                peak[i]=max(k[i],f[i].end)+1;
            }
            // Tighten an opposing voltage only on the active part of a face.
            if(dur)for(int i=bad?2:0;i<(bad?4:2);i++){
                auto c=move(i,f[i].cut,true);
                if(c.rate<0 && c.cut>-g[i^2]){
                    Z excess=c.end-k[i]-up(c.rate*dur,1000);
                    if(excess>0){
                        auto t=move(i,max(-g[i^2],c.cut-int(up(excess,33000))),true);
                        if(t.end<c.end)c=t;
                    }
                }
                if(c.end<f[i].end)f[i]=c;
            }
            Quad proposed;
            bool valid=true,close=true;
            for(int i=0;i<4;i++){
                peak[i]=max(k[i],f[i].end)+1;
                int h=max(before[i],level(i,peak[i],1450,true)+1);
                if(!dur&&f[i].rate>0)h=max(h,g[i]+max(8,24-rep));
                if(h>g[i])valid=false;
                if(g[i]>h+3)close=false;
                proposed[i]=rep>=5?max(h,g[i]):h;
            }
            if(!valid||(!close&&rep<5)){g=proposed;continue;}
            if(used>=5000)throw Split{};
            Quad x;
            for(int i=0;i<4;i++){
                k[i]=f[i].end;
                x[i]=level(i,k[i],g[i],false);
                if(x[i]<g[i]&&Q(i,x[i],g[i],false)<=k[i])x[i]=g[i];
                out[16*used+i]=g[i];out[16*used+4+i]=x[i];
                out[16*used+8+i]=f[i].cut;out[16*used+12+i]=f[i].proj;
            }
            for(int i=0;i<2;i++)if(x[i]+x[i^2]<0)throw Split{};
            used++;g=x;
            return;
        }
        throw Split{};
    }
    void run(int mode,int width){
        if(mode==3){step({0,V},0);return;}
        for(int t=0;t<rise;t+=dt){
            int h=min(t+dt,rise);
            step({v*t/rise,int(up(V*h,rise))},h-t);
        }
        for(int t=rise;t<width;t+=dt)step({v,V},min(dt,width-t));
        if(mode!=1)step({v,V},0);
        for(int t=fall;t>0;t-=dt){
            int h=max(0,t-dt);
            step({v*h/fall,int(up(V*t,fall))},t-h);
        }
        if(!mode)step({0,0},0,true);
    }
};
extern "C" int propose(const int *in,int mode,int width,int *steps){
    try{
        if(table.empty())table.resize(1<<19);
        Search s(in,mode!=0,steps);
        s.run(mode,width);
        return s.used;
    }catch(...){return 0;}
}
