// First contact envelope: rotate the ACTUAL evaluated triangles extracted by flanks.py.
// Test one local tooth period in the common frame. Nominal tooth counts only set the
// rolling angles and the units of output. Contact uses SAT on the two bodies at every phase.
#define GLOBUS_TEST
#include "sweep.cpp"
#include <map>
#include <numbers>
constexpr double pi=std::numbers::pi;
constexpr double deg=180/pi;
D mul(const D&a,double k){return {a[0]*k,a[1]*k,a[2]*k};}
double norm(const D&a){return sqrt(dot(a,a));}
string readString(istream& f){string s;s.resize(read1<u>(f));f.read(s.data(),s.size());return s;}
struct Rotor : Mesh{
 D c,axis;
 vector<D> centre,A,B;
 void load(istream& fi){
  name=readString(fi);
  u nv=read1<u>(fi),nt=read1<u>(fi);
  c=read1<D>(fi);axis=read1<D>(fi);
  readv(fi,p,nv);readv(fi,triangles,nt);
  if(!nt||!nv||abs(norm(axis)-1)>1.e-5)throw runtime_error("bad gear");
  for(auto&x:p){
   D r=x-c,a=c+mul(axis,dot(r,axis));centre.push_back(a);A.push_back(x-a);B.push_back(cross(axis,r));
  }
  init();
 }
 void setAngle(double phase){
  double s=sin(phase),co=cos(phase);
  for(u j=0;j<p.size();j++)p[j]=centre[j]+mul(A[j],co)+mul(B[j],s);
  // Refit the rigidly rotated hierarchy without rebuilding it.
  for(auto it=bvh.rbegin();it!=bvh.rend();++it){
   auto&x=*it;Bounds bb;
   if(x.left){
    bb=bvh[x.left].box;
    bb.include(bvh[x.right].box.l);bb.include(bvh[x.right].box.h);
   }else{
    for(u k=x.offset;k<x.offset+x.n;k++)for(auto i:triangles[k].i)bb.include(p[i]);
   }
   x.box=bb;
  }
 }
};
struct Scan{
 string group;u first,second,z,w;
 double module,relative;
 void load(istream& fi){
  group=readString(fi);first=read1<u>(fi);second=read1<u>(fi);z=read1<u>(fi);w=read1<u>(fi);module=read1<double>(fi);relative=read1<double>(fi);
 }
};
int main(int argc,char**argv)try{
 if(argc<3)throw runtime_error("flanks [scene.bin] [output prefix] [phases=32] [refinements=12]");
 auto start=chrono::steady_clock::now();
 ifstream f(argv[1],ios::binary);
 if(read1<u>(f)!=0x5a475234)throw runtime_error("Wrong header");
 u ng=read1<u>(f),nc=read1<u>(f);
 unsigned N=argc>3?stoul(argv[3]):32;
 unsigned K=argc>4?stoul(argv[4]):12;
 vector<Rotor> gears(ng);
 for(auto&g:gears)g.load(f);
 vector<Scan> pairs(nc);
 for(auto&g:pairs)g.load(f);
 string dest=argv[2];ofstream csv(dest+".csv",ios::binary),detail(dest+"_profile.csv",ios::binary);
 csv<<"\xef\xbb\xbf" "family,part_A,part_B,N_A,N_B,module_mm,local_B_per_A,axis_distance_mm,min_minus_deg,min_plus_deg,min_total_deg,max_total_deg,min_arc_at_pitch_mm,max_arc_at_pitch_mm,binds,no_flank,phases\n"<<setprecision(10);
 detail<<"\xef\xbb\xbf" "id,phase,phase_A_deg,phase_B_deg,free_minus_B_deg,free_plus_B_deg,total_arc_at_pitch_mm,nominal_intersection\n"<<setprecision(10);
 size_t bind=0,miss=0,count=0;uint64_t calls=0;
 map<string,u>hist;Sweep zero(D{},D{});
 for(auto&test:pairs){
  ++count;auto&a=gears[test.first];auto&b=gears[test.second];
  unsigned bad=0,far=0;double tA=2*pi/test.z,tB=2*pi/test.w,lo=100.,hi=-1.,m=100.,p=100.,r=test.module*test.w/2;
  ++hist[test.group];
  D d=b.c-a.c,pr=cross(a.axis,b.axis);double ax=norm(pr)<1.e-5?norm(cross(d,a.axis)):abs(dot(d,pr))/norm(pr);
  for(u n=0;n<N;n++){
   double aa=tA*n/N,bb=aa*test.relative;a.setAngle(aa);
   auto touches=[&](double angle){
    ++calls;b.setAngle(bb+angle);Interval ii;return overlap(a,0,b,0,zero,ii);
   };
   bool contact=touches(0.);
   auto freeAngle=[&](double sign){
    if(contact)return 0.;
    double x=0.,y=tB*.0625;
    while(!touches(sign*y)){
     x=y;y+=tB*.0625;
     if(y>tB*.53125){++far;return -tB;}
    }
    for(unsigned k=0;k<K;k++){
     double mid=(x+y)*.5;
     if(touches(sign*mid))y=mid;else x=mid;
    }
    return (x+y)*.5;
   };
   double minus=freeAngle(-1),plus=freeAngle(+1),gap=minus+plus;
   if(contact)++bad;
   m=min(m,minus);p=min(p,plus);lo=min(lo,gap);hi=max(hi,gap);
   detail<<count<<','<<n<<','<<aa*deg<<','<<bb*deg<<','<<minus*deg<<','<<plus*deg<<','<<gap*r<<','<<contact<<'\n';
  }
  bind+=bad;miss+=far;
  csv<<test.group<<",\""<<a.name<<"\",\""<<b.name<<"\","<<test.z<<','<<test.w<<','<<test.module<<','<<test.relative<<','<<ax<<','<<m*deg<<','<<p*deg<<','<<lo*deg<<','<<hi*deg<<','<<lo*r<<','<<hi*r<<','<<bad<<','<<far<<','<<N<<'\n';
  if(bad||far||test.group=="worm")cout<<"PAIR "<<count<<' '<<a.name<<" x "<<b.name<<" binds "<<bad<<" missed "<<far<<" pitch arc mm "<<lo*r<<".."<<hi*r<<endl;
  if(count%20==0){cout<<"PHASES "<<count<<" / "<<nc<<endl;csv.flush();detail.flush();}
 }
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 ofstream record(dest+".json");
 record<<"{\"surfaces\":"<<ng<<", \"pairs\":"<<nc<<", \"pose_count\":"<<nc*N<<", \"phases\":"<<N<<", \"refinements\":"<<K<<", \"eps_mm\":"<<eps<<", \"default_intersections\":"<<bind<<", \"absent_flanks\":"<<miss<<", \"bvh_calls\":"<<calls<<", \"triangle_tests\":"<<narrow<<", \"elapsed_s\":"<<elapsed<<", \"classes\":{";
 bool init=true;for(auto&h:hist){record<<(init?"":",")<<"\""<<h.first<<"\":"<<h.second;init=false;}record<<"}}\n";
 cout<<"RESULT "<<ng<<" gears "<<nc<<" pairs "<<nc*N<<" poses: "<<bind<<" nominal intersections and "<<miss<<" missing flanks. "<<elapsed<<" s."<<endl;
 return (bind||miss)?2:0;
}catch(const exception&e){cerr<<e.what()<<endl;return 1;}
