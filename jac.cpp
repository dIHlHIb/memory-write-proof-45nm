#include <charge.hpp>
#include <iomanip>
#include <cstdlib>
#include <memory>
#include <functional>
using namespace std;
long countLeaves=0;
double low[4]={100,100,100,100},high[4]={-100,-100,-100,-100};
bool scan(int k,Box b,bool rev,const Device &c,const Device &mid,int depth){
    int a=rev?2:0,h=2-a;
    if(b[a].hi<b[h].lo)return true;
    b[a].lo=max(b[a].lo,b[h].lo);b[h].hi=min(b[a].hi,b[h].hi);
    Point o={b[0].mid(),b[1].mid(),b[2].mid()};
    try{
        auto z=eval(c,mid,b,o,rev);
        B v[]={z.q[0].p[0],z.q[1].p[1],-z.q[0].p[1],-z.q[1].p[0]};
        if(k>=2){v[0]=z.q[2].p[2];v[2]=-z.q[2].p[1];}
        // For a driven access drain and gate, only the source row
        // enters the storage charge map.
        int stride=k>=2?2:1;
        bool ok=true;
        for(int i=0;i<4;i+=stride)ok&=v[i].lo>=0&&v[i].hi<=(i==0?1.125:i==1?1.:i==2?.625:.75);
        if(ok){
            countLeaves++;
            for(int i=0;i<4;i+=stride){low[i]=min(low[i],v[i].lo);high[i]=max(high[i],v[i].hi);}
            return true;
        }
        if(depth>=45){for(B u:v)cerr<<u.lo<<" "<<u.hi<<"  ";cerr<<endl;}
    }catch(const runtime_error &e){if(depth>=45)cerr<<e.what()<<endl;}
    if(depth>=45||calls>3000000){
        for(B u:b)cerr<<u.lo<<" "<<u.hi<<"  ";cerr<<endl;return false;
    }
    int axis=1;double w=0;
    for(int i=0;i<3;i++){
        double r=(b[i].hi-b[i].lo)*(i==h?1.15:i==1?1.:.28);
        if(r>w)axis=i,w=r;
    }
    auto b2=b;b[axis].hi=b2[axis].lo=o[axis];
    return scan(k,b,rev,c,mid,depth+1)&&scan(k,b2,rev,c,mid,depth+1);
}
int main(int argc,char**argv){
    if(argc!=2 || string(argv[1])!="10")return 2;
    cout<<setprecision(17);
    for(int t=0;t<85;t+=atoi(argv[1])){
        int u=min(85,t+atoi(argv[1]));
        Tcell=B(t,u);Tk=dec(273.15)+Tcell;thermal=dec(8.617087e-5)*Tk;
        for(int k=0;k<4;k++){
            Device c(k!=1),mid(k!=1,0,Tcell.mid());
            Box b={B(-250,1280)/1000,B(-275,1305)/1000,0};
            if(k>=2){b[2]=b[0];b[0]=k==2?B(0):B(970,1030)/1000;b[1]=B(945,1055)/1000;}
            for(bool rev:{false,true})if(!scan(k,b,rev,c,mid,0)){
                cerr<<"error "<<calls<<" at "<<t<<" "<<k<<endl;return 2;
            }
            cout<<t<<" "<<u<<" "<<k<<" "<<calls<<" "<<countLeaves;
            for(int j=0;j<4;j++)cout<<" "<<low[j]<<" "<<high[j];
            cout<<endl;
        }

    }
}
