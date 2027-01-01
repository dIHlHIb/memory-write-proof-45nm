// A point challenger adapted from the independent physical-node solver.
// No proof engine or enclosure code linked into this module.
#include <normalized.hpp>
#include <array>
using namespace std;
using V=array<double,2>;
V add(V x,V y,double h){return {x[0]+h*y[0],x[1]+h*y[1]};}
Opt geometry(){
    Opt o;
    o.W=.5e-6;o.ad=.05e-12;o.as=.055e-12;o.pd=.80e-6;o.ps=.70e-6;
    return o;
}
struct AD {
    Mos n,p;
    const double *a;
    int pd,pu,ax;
    AD(const char* path,const double* u,int nd,int np,int na):
        n(path,true,u[1],geometry()),p(path,false,u[1],geometry()),a(u),
        pd(nd),pu(np),ax(na){}
    V slope(V x,V control,V change)const{
        double v=a[0],U[]={x[0],x[1],0,v,control[0],control[1],v-control[1]};
        V f{}; double M[2][2]={{a[4],0},{0,a[5]}};
        int pos=6;
        auto stamp=[&](const Mos& dev,int d,int g,int s,int cnt){
            double k=dev.sgn;
            auto norm=[&](double x){return k>0?x:v-x;};
            int end=pos+cnt, wire[]={d,g,s};
            while(pos<end){
                int h=pos++;
                while(pos<end&&a[pos]==a[h])pos++;
                double mul=pos-h;
                auto out=dev.norm(norm(U[d]),norm(U[g]+a[h]),norm(U[s]));
                for(int i=0;i<3;i++)if(wire[i]<2){
                    int l=wire[i];f[l]-=k*mul*out.i[i].v;
                    for(int j=0;j<3;j++){
                        double c=mul*out.q[i].d[j];
                        if(wire[j]<2)M[l][wire[j]]+=c;
                        if(wire[j]==4)f[l]-=c*change[0];
                        if(wire[j]==5)f[l]-=c*change[1];
                        if(wire[j]==6)f[l]+=c*change[1];
                    }
                }
            }
        };
        stamp(n,0,1,2,pd);stamp(p,0,1,3,pu);
        stamp(n,1,0,2,pd);stamp(p,1,0,3,pu);
        stamp(n,5,4,0,ax);stamp(n,6,4,1,ax);
        double d=M[0][0]*M[1][1]-M[0][1]*M[1][0];
        if(!(d>1))throw runtime_error("singular");
        return {(M[1][1]*f[0]-M[0][1]*f[1])/d,(M[0][0]*f[1]-M[1][0]*f[0])/d};
    }
    V step(V x,V w,V dw,double dt)const{
        V mid=add(w,dw,dt/2);
        V u=slope(x,w,dw),v=slope(add(x,u,dt/2),mid,dw),
          t=slope(add(x,v,dt/2),mid,dw),z=slope(add(x,t,dt),add(w,dw,dt),dw);
        return add(add(x,add(u,z,1),dt/6),add(v,t,1),dt/3);
    }
};
extern "C" int challenge(const char* path,int nd,int np,int na,const double* a,
                          double rise,double fall,double w,double dt,double* out){
    try{
        AD c(path,a,nd,np,na);
        double v=a[0];
        V x={v-a[2],a[3]},start={0,0};
        auto phase=[&](double t,V target,bool test=false){
            if(t>0){
                int count=int(ceil(t/dt));
                V slope={(target[0]-start[0])/t,(target[1]-start[1])/t};
                for(int i=0;i<count;i++){
                    x=c.step(x,add(start,slope,t*i/count),slope,t/count);
                    if(!(abs(x[0])<1.6&&abs(x[1])<1.6))throw runtime_error("range");
                    if(test){out[2]=max(out[2],x[0]);out[3]=min(out[3],x[1]);}
                }
            }
            start=target;
        };
        phase(rise,{v,0});phase(w-rise,{v,0});phase(fall,{0,0});
        out[2]=out[0]=x[0];out[3]=out[1]=x[1];
        phase(2,{0,v},true);phase(40,{0,v},true);phase(2,{0,0},true);phase(60,{0,0},true);
        return 1;
    }catch(...){return 0;}
}
