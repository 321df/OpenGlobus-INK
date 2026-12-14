#include <cstdint>
#include <utility>
#include <limits>
#include <tuple>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <numbers>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr double pi=numbers::pi,tau=2*pi,tooth=tau/60.,deg=pi/180.;
constexpr int N=80;
using Vec=array<double,N>;
struct Config {
 double limitA=0,rotorB=0,overrunB=0,rise=.0015;
 double engage=1.5,vm=12,reverse=5,ve=24,vo=24,width=.12,drag=0,daydrag=0,pushK=6,pushN=.004,baseNm=.00016,hold=.008,buffer=.46,bias=0,dogK=12,ret=.00018,stroke=tooth+.0017;
 int hz=4800,fps=120,seconds=9,motor=1,start=48,res=256;
 string cut="none";double period=90.11;
};
struct Link {
 int n=0,id[9]{};double val[9]{};
 Link()=default;
 explicit Link(int i){add(i,1);}
 void add(int i,double s){
  if(!s)return;
  for(int j=0;j<n;j++)if(id[j]==i){val[j]+=s;return;}
  if(n>=9)throw runtime_error("sparse row");
  id[n]=i;val[n++]=s;
 }
 Link operator*(double s)const{Link a=*this;for(int i=0;i<n;i++)a.val[i]*=s;return a;}
 Link operator-()const{return *this*(-1);}
 Link operator+(const Link& x)const{Link a=*this;for(int i=0;i<x.n;i++)a.add(x.id[i],x.val[i]);return a;}
 Link operator-(const Link& x)const{return *this+(-x);}
 double dot(const Vec& a)const{double u=0;for(int i=0;i<n;i++)u+=val[i]*a[id[i]];return u;}
 double dot(const Link& a)const{double u=0;for(int i=0;i<n;i++)for(int j=0;j<a.n;j++)if(id[i]==a.id[j])u+=val[i]*a.val[j];return u;}
 void apply(Vec& a,double x)const{for(int i=0;i<n;i++)a[id[i]]+=val[i]*x;}
};
struct Part{double m,J,T;};
struct Mesh{
 string tag;int a,b,n;vector<double> lo,hi;Link x,y;
 double margin=0,maxphase=0,intrusion=0,impulse=0,peak=0,first=-1,flank=0;int loaded=0;bool enabled=true;
};
struct Rig{
 Config c;map<string,Part> mass;map<string,Link> axes;vector<Mesh> meshes;
 int n=0;Vec q{},v{},J{},damp{};
 int e,o,ee,oo,mot,t,jaw,hubO=-1;
 Link g,r,p,third,longitude,day;
 array<Vec,5> hub{};double lat=0,lc=0,dlat=0,dlc=0,ddlat=0,ddlc=0;
 int independent(string k){axes[k]=Link(n);if(n>=N)throw runtime_error("DOF capacity");return n++;}
 Link shaft(string name){return axes.at(name);}
 void inertia(const Link& x,double m){
  for(int i=0;i<x.n;i++)for(int j=0;j<x.n;j++){
   double w=m*x.val[i]*x.val[j];int a=x.id[i],b=x.id[j];
   if(a==b)J[a]+=w;else if(a<5&&b<5)hub[a][b]+=w;
   else if(abs(w)>1e-18)throw runtime_error("mass block");
  }
 }
 static string di(int i){return string(i<10?"D0":"D")+to_string(i);}
 explicit Rig(const Config& opts):c(opts){
  ifstream m("Source/mass.tsv");string key;Part part;
  while(m>>key>>part.m>>part.J>>part.T)mass[key]=part;
  if(mass.size()!=122)throw runtime_error("mass table");
  for(string k:{"D05C","D08C","S","T","P"})independent(k);
  e=independent("E");o=independent("O");ee=independent("armE");oo=independent("armO");
  for(string k:{"F","H","J","Y","B"})independent(k);
  mot=independent("motor");independent("compound");t=independent("landing");independent("out");
  for(int i=1;i<=10;i++)for(string k:{"A","B","P","Q","C","X"}){
   if((i==5||i==8)&&(k=="C"||k=="X"))continue;
   independent(di(i)+k);
  }
  jaw=n;
  for(int i=0;i<4;i++)independent(string(i%2?"push":"lock")+(i<2?"E":"O"));
  // Remote connections, outside of the modelled meshes, use ideal reversible ratios.
  auto port=[&](int i){return shaft(di(i)+"X")*(-28./36);};
  auto plug=[&](int i,Link a,Link b){axes[di(i)+"L"]=-a;axes[di(i)+"R"]=-b;};
  day=shaft("Y");Link base=shaft("B")*(-2.5);double mn=floor(c.period),ten=floor(c.period*10+.0001)/10;
  plug(1,base*(2./92),base*(2/mn-2./92));plug(2,base*(2/ten-2/mn),base*(2/c.period-2/ten));
  plug(3,port(1)*2,port(2)*2);third=port(3);
  plug(4,third*2,Link{});plug(5,port(4)*(-2),shaft("out"));
  plug(6,day*2,Link{});plug(7,port(6)*2,shaft("landing")*2);
  plug(8,port(7)*(-2),port(4)*(-2));
  g=-shaft("D05C");r=-shaft("D08C")-g;
  plug(9,port(6)*2,g*(-2));plug(10,port(9)*2,Link{});
  axes["R"]=r;p=shaft("P");longitude=port(10);
  for(string k:{"G","ca","cb","pot"})axes[k]=g;
  axes["sun"]=g*.5;axes["lon"]=longitude;axes["K"]=-third;axes["n0"]=third*(-.1);
  axes["limit"]=Link(t);axes["worm"]=Link(t)*(-40);
  for(auto& [name,a]:axes){
   if(name.starts_with("lock")||name.starts_with("push"))continue;
   auto par=mass.at(name);inertia(a,par.J);
   if(name[0]=='D'&&(name.back()=='P'||name.back()=='Q'))inertia(shaft(name.substr(0,3)+"C"),par.T);
  }
  // Rotational kinetic energy of the four axes riding on the moving globe carrier.
  for(auto [name,tilt]:vector<pair<string,double>>{{"R",0},{"S",19.1},{"T",38.2},{"P",51.8}}){
   auto par=mass.at(name);auto a=shaft(name);double cc=cos(tilt*deg);
   inertia(g,par.J*cc*cc+par.T*(1-cc*cc));
   inertia(g+a,par.J*cc);inertia(g,-par.J*cc);inertia(a,-par.J*cc);
  }
  // The moving plunger carries a steel blade (14.57 mg) and guide pin (~0.77 mg).
  // Its orbital inertia at zero lift is already included in the rocker.
  for(int i=0;i<4;i++)J[jaw+i]=.00001534;
  if(c.overrunB>0){
   // Split the existing 20T pinion and its boss from the ratchet. SI inertia
   // values from Source/parts.csv. Total mass and polar inertia are unchanged.
   hubO=independent("pinO");
   J[hubO]=6.6516477253041125e-9+8.139338049841991e-10;
   J[o]-=J[hubO];
  }
  J[mot]+=1.4e-7;
  for(int i=0;i<n;i++){
   if(!(J[i]>0))throw runtime_error("nonpositive moment");
   damp[i]=max(1e-7,min(J[i]/.028,.0004));
  }
  for(int i=0;i<4;i++)damp[jaw+i]=.014;
  damp[e]=damp[o]=.000070;damp[ee]=damp[oo]=.000081;
  if(hubO>=0){damp[hubO]=0.;}
  damp[t]=.025;damp[mot]=.011/(26*26);
  damp[0]+=c.drag;damp[day.id[0]]+=c.daydrag;
  ifstream f("Models/flanks"+to_string(c.res)+".tsv");string id;
  while(f>>id){
   Mesh z;z.tag=id;f>>z.a>>z.b>>z.n;
   z.lo.resize(z.n);z.hi.resize(z.n);
      // Interpolation allowance inside both geometric limits, in pitches.
   for(int i=0;i<z.n;i++){f>>z.lo[i]>>z.hi[i];z.lo[i]+=.00015;z.hi[i]-=.00015;}
   double l,h,err;f>>l>>h>>err;if(!f||l<=0||h>.06||z.n!=c.res)throw runtime_error("invalid flanks");
   if(id[0]=='D'){
    string tag=id.substr(0,3);auto a=shaft(tag+id[3]),b=shaft(tag+(id[4]=='O'?'X':id[4]));
    if(id[4]=='P'||id[4]=='Q')a=a-shaft(tag+"C");
    z.x=a;z.y=b;
   }else{
    static const map<string,pair<string,string>> names={{"E1",{"E","F"}},{"E2",{"F","H"}},{"E3",{"H","J"}},{"E4",{"J","Y"}},{"O1",{"O","B"}},
      {"L1",{"motor","compound"}},{"L2",{"compound","landing"}},{"L3",{"landing","out"}},
      {"G1",{"R","S"}},{"G2",{"S","T"}},{"G3",{"T","P"}}};
    auto a=names.at(id);z.x=shaft(a.first);z.y=shaft(a.second);
   }
   if(hubO>=0&&id=="O1")z.x=Link(hubO);
   z.enabled=id!=c.cut;meshes.push_back(z);
  }
  if(meshes.size()!=79)throw runtime_error("missing contact tables");
  if(c.cut!="none"&&none_of(meshes.begin(),meshes.end(),[&](auto& x){return !x.enabled;}))throw runtime_error("unknown cut");
 }
 void cams(){
  double a=g.dot(q),x=cos(a),y=sin(a),k=.618,f=.78586;
  double root=sqrt(1-f*f*y*y),w=x*x+k*k*y*y;
  lat=asin(f*y);lc=atan2((1-k)*x*y,x*x+k*y*y);
  dlat=f*x/root;ddlat=f*y*(f*f-1)/(root*root*root);
  dlc=1-k/w;ddlc=2*k*(k*k-1)*x*y/(w*w);
 }
};
