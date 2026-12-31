// Two numerical challengers. Neither supplies any proof bounds.
#include <normalized.hpp>
#include <pair.hpp>
#include <vector>
using namespace std;
using V=array<double,2>;
V add(V x,V y,double h){return {x[0]+h*y[0],x[1]+h*y[1]};}
Opt geometry(){
    Opt o;
    o.W=.5e-6;o.ad=.05e-12;o.as=.055e-12;o.pd=.80e-6;o.ps=.70e-6;
    return o;
}
// Independent physical-node derivatives, including word feedthrough.
struct AD {
    Mos n,p;
    const double *a;
    double ratio;
    AD(const char* path,const double* u,double r):
        n(path,true,u[1],geometry()),p(path,false,u[1],geometry()),a(u),ratio(r){}
    V slope(V x,double w,double dw)const{
        double v=a[0],U[]={x[0],x[1],0,v,w};
        V f{}; double M[2][2]={{a[4],0},{0,a[5]}};
        int pos=6;
        auto stamp=[&](const Mos& dev,int d,int g,int s,int cnt,double factor=1.){
            double k=dev.sgn;
            auto norm=[&](double x){return k>0?x:v-x;};
            int end=pos+cnt, wire[]={d,g,s};
            while(pos<end){
                int h=pos++;
                while(pos<end&&a[pos]==a[h])pos++;
                double mul=factor*(pos-h);
                auto out=dev.norm(norm(U[d]),norm(U[g]+a[h]),norm(U[s]));
                for(int i=0;i<3;i++)if(wire[i]<2){
                    int l=wire[i];f[l]-=k*mul*out.i[i].v;
                    for(int j=0;j<3;j++){
                        double c=mul*out.q[i].d[j];
                        if(wire[j]<2)M[l][wire[j]]+=c;
                        if(wire[j]==4)f[l]-=c*dw;
                    }
                }
            }
        };
        stamp(n,0,1,2,6);stamp(p,0,1,3,2);
        stamp(n,1,0,2,6);stamp(p,1,0,3,2);
        stamp(n,2,4,0,4,ratio/2);stamp(n,3,4,1,4,ratio/2);
        double d=M[0][0]*M[1][1]-M[0][1]*M[1][0];
        if(!(d>1))throw Split{};
        return {(M[1][1]*f[0]-M[0][1]*f[1])/d,(M[0][0]*f[1]-M[1][0]*f[0])/d};
    }
    V step(V x,double w,double W,double dt)const{
        double dw=(W-w)/dt;
        V u=slope(x,w,dw),v=slope(add(x,u,dt/2),(w+W)/2,dw),
          t=slope(add(x,v,dt/2),(w+W)/2,dw),z=slope(add(x,t,dt),W,dw);
        return add(add(x,add(u,z,1),dt/6),add(v,t,1),dt/3);
    }
};
// Independent assembly of total charge, implicit endpoint trapezoids.
struct Trap {
    Finger<double> n,p;
    const double *a;
    double ratio;
    Trap(const double* u,double r):n(0,u[1]),p(1,u[1]),a(u),ratio(r){}
    struct State{V q,i;};
    State state(V x,double w)const{
        State t{{x[0]*a[4],x[1]*a[5]},{}};
        for(int j=0;j<2;j++){
            double d=x[j],g=x[1-j],v=a[0];
            for(int l=0;l<8;l++){
                bool isP=l>=6;double s=isP?-1:1;
                auto pol=[&](double y){return isP?v-y:y;};
                auto z=(isP?p:n).eval(pol(d),pol(g+a[6+8*j+l]),0,pol(d)<0);
                t.q[j]+=s*z.q[0];t.q[1-j]+=s*z.q[1];
                t.i[j]-=s*z.i[0];t.i[1-j]-=s*z.i[1];
            }
            for(int l=0;l<4;l++){
                auto z=n.eval(j*v,w+a[22+4*j+l],d,j*v<d);
                t.q[j]+=ratio*.5*z.q[2];t.i[j]-=ratio*.5*z.i[2];
            }
        }
        return t;
    }
    V step(V x,double w,double W,double dt)const{
        auto z=state(x,w);
        V target=add(z.q,z.i,dt*.5);
        for(int i=0;i<40;i++){
            auto r=state(x,W);
            V err=add(add(target,r.i,dt*.5),r.q,-1);
            if(abs(err[0])+abs(err[1])<1e-11)return x;
            x=add(x,err,1./33);
        }
        throw Split{};
    }
};
template<class T> void run(T& c,const double *a,double width,double after,double h,double *out){
    double v=a[0];
    V x={v-a[2],a[3]};
    int at=0;
    auto phase=[&](double b,double e,double t){
        int m=ceil(t/h);
        for(int k=0;k<m;k++){
            x=c.step(x,b+(e-b)*k/m,b+(e-b)*(k+1)/m,t/m);
            if(!(abs(x[0])<1.5&&abs(x[1])<1.5))throw Split{};
            if(at==6){out[8]=max(out[8],x[0]);out[9]=min(out[9],x[1]);}
        }
        for(double y:x)out[at++]=y;
    };
    phase(0,v,24);phase(v,v,width-24);phase(v,0,24);
    out[8]=x[0];out[9]=x[1];
    phase(0,0,after);
}
extern "C" int simulate(const char *path,int method,const double *a,double r,double w,double post,double dt,double *out){
    try{
        if(method){Trap c(a,r);run(c,a,w,post,dt,out);}
        else {AD c(path,a,r);run(c,a,w,post,dt,out);}
        return 0;
    }catch(...){return -1;}
}
