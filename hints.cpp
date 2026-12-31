// Scalar values used only to propose bounds. No verification depends on
// the samples. The verifier never calls this code.
#include <pair.hpp>
#include <map>
using namespace std;
using Key=array<int,2>;
map<Key,Finger<double>> models;
extern "C" int guess(int loT,int hiT,int p,int j,int sign,int q,const int* b){
    try {
        double best=-INFINITY;
        for(int T:{loT,hiT}){
            auto& dev=models.try_emplace({p,T},p,T).first->second;
            for(int x:{b[0],b[1]})for(int g:{b[2],b[3]})for(int y:{b[4],b[5]}){
                auto z=dev.eval(x*.001,g*.001,y*.001,x<y,j==3);
                best=max(best,sign*(j==3?-(z.i[0]+z.i[2]):q?z.q[j]:-z.i[j]));
            }
        }
        if(!(abs(best)<1000))return 2000000000;
        return int(ceil(best*1e6));
    }catch(...){return 2000000000;}
}
