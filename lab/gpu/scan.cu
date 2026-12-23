// ARIC synthetic ray benchmark. Same source builds as C++17 or NVIDIA CUDA.
// Each thread compares a cable to clear floor with the same range perturbations.
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#define HD __host__ __device__
#define CHECK(call) do { auto code=(call); if(code!=cudaSuccess) throw std::runtime_error(cudaGetErrorString(code)); } while(false)
#else
#define HD
#endif

struct Case { int hz; double speed; int mm, skew; double drift; int noise; };
constexpr double RAD=3.14159265358979323846/180.0;

// One reproducible pseudo-random stream per case and sampling phase.
// Reproducibility only. Not intended for security or hardware modeling.
HD double uniform(uint64_t& x){
    x+=0x9e3779b97f4a7c15ULL;
    uint64_t v=x;
    v=(v^(v>>30))*0xbf58476d1ce4e5b9ULL;
    v=(v^(v>>27))*0x94d049bb133111ebULL;
    return ((v^(v>>31))>>12)*0x1p-52+0x1p-53;
}
HD bool good(double d,double ca,double sa){
    const double h=.115-d*ca*sin(6*RAD);
    return d>=.07 && d<=2.4 && fabs(d*sa)<.325 && h>=.003 && h<.045;
}
HD unsigned char trial(Case c,int index,int phase,int seed){
    uint64_t rng=(uint64_t(seed)<<40) ^ (uint64_t(index)<<22) ^ uint64_t(phase);
    const double r=c.mm/2000., z=.115-r, pitch=(6+c.drift)*RAD;
    const double ct=cos(c.skew*RAD),st=sin(c.skew*RAD),step=c.speed/c.hz;
    // Fixed 64 phase positions per replicate. Each replicate has fresh noise.
    const double initial=1.42-(phase%64)/64.*step;
    unsigned char result=0;
    for(int frame=0; initial-frame*step>.68 && result!=3; ++frame){
        const double q=(initial-frame*step)*ct;
        int cable=0,blank=0;
        for(int i=0; i<(c.hz==20 ? 181:93); ++i){
            const double a=-.58+i*(c.hz==20 ? 1.16/180. : .72*RAD);
            const double ca=cos(a),sa=sin(a),vz=ca*sin(pitch);
            const double normal=ca*cos(pitch)*ct+sa*st, aa=vz*vz+normal*normal;
            const double p=q*normal+z*vz, disc=p*p-aa*(q*q+z*z-r*r);
            const double floor=.115/vz;
            const double hit=disc>=0 ? (p-sqrt(disc))/aa : floor;
            const double u=uniform(rng),v=uniform(rng);
            const double err=c.noise*.001*sqrt(-2*log(u))*cos(360*RAD*v);
            cable=good((hit>0 && hit<floor ? hit:floor)+err,ca,sa)?cable+1:0;
            blank=good(floor+err,ca,sa)?blank+1:0;
            if(cable>=3)result|=1;
            if(blank>=3)result|=2;
            if(result==3)break;
        }
    }
    return result;
}

#ifdef __CUDACC__
__global__ void scans(const Case* cases,unsigned char* out,int n,int first,int seed){
    int k=blockIdx.x*blockDim.x+threadIdx.x;
    if(k<n*900)out[k]=trial(cases[k/n],k/n,first+k%n,seed);
}
#endif

int main(int argc,char** argv){
  try {
    if(argc!=4)throw std::runtime_error("Use SEED FIRST_REPLICATE COUNT");
    const int seed=std::stoi(argv[1]),first=std::stoi(argv[2]),count=std::stoi(argv[3]);
    if(seed<0||seed>1000000||first<0||first>60000||count<1||count>256)
        throw std::runtime_error("Invalid seed, first replicate or count");
    std::vector<Case> cases;
    for(int hz:{6,20})for(double v:{.12,.2,.54})for(int mm:{6,8,10,12,20})
    for(int skew:{-30,0,30})for(double drift:{-.2,-.1,0.,.1,.2})for(int noise:{4,20})
        cases.push_back({hz,v,mm,skew,drift,noise});
    const int n=count*64;
    std::vector<unsigned char> output(cases.size()*n);
#ifdef __CUDACC__
    cudaDeviceProp info{};
    CHECK(cudaGetDeviceProperties(&info,0));
    std::cerr<<"CUDA device "<<info.name<<"\n";
    Case* dc=nullptr;
    unsigned char* out=nullptr;
    CHECK(cudaMalloc(&dc,cases.size()*sizeof(Case)));
    CHECK(cudaMalloc(&out,output.size()));
    CHECK(cudaMemcpy(dc,cases.data(),cases.size()*sizeof(Case),cudaMemcpyHostToDevice));
    scans<<<(output.size()+127)/128,128>>>(dc,out,n,first*64,seed);
    CHECK(cudaGetLastError());
    CHECK(cudaDeviceSynchronize());
    CHECK(cudaMemcpy(output.data(),out,output.size(),cudaMemcpyDeviceToHost));
    CHECK(cudaFree(out));CHECK(cudaFree(dc));
    // Check two phase positions per condition on the host before releasing results.
    for(int i=0;i<900;i++)for(int k:{0,n-1})
        if(output[i*n+k]!=trial(cases[i],i,first*64+k,seed))
            throw std::runtime_error("CPU and GPU classifications differ. Inspect before merging.");
    std::cerr<<"CPU parity checks passed for 1800 phase samples\n";
#else
    std::cerr<<"CPU reference\n";
    for(int i=0;i<900;i++)for(int k=0;k<n;k++)
        output[i*n+k]=trial(cases[i],i,first*64+k,seed);
#endif
    std::cout<<"case,hz,speed_mps,diameter_mm,skew_deg,drift_deg,noise_mm,pairs,cable_only,neither,both,blank_only\n";
    for(int i=0;i<900;i++){
        const auto &c=cases[i];int tally[4]={};
        for(int k=0;k<n;k++)++tally[output[i*n+k]];
        std::cout<<i<<','<<c.hz<<','<<c.speed<<','<<c.mm<<','<<c.skew<<','<<c.drift<<','<<c.noise<<','
                 <<n<<','<<tally[1]<<','<<tally[0]<<','<<tally[3]<<','<<tally[2]<<'\n';
    }
  } catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
