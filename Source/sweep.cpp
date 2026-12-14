// Rigid-service sweep for the Globus model, C++20. Motion units mm.
// Test translating triangles with interval SAT, not just a sequence of static meshes.
// When orthogonal components overlap in time use an independent displacement box
// (conservative - a candidate then needs inspection). No claim about arbitrary rotations.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <iomanip>
#include <string>
#include <vector>
#include <limits>
#include <stdexcept>
using namespace std;
using u=uint32_t;
struct D{ double x[3];double&operator[](int i){return x[i];}double operator[](int i)const{return x[i];} };
static_assert(sizeof(D)==24);
D operator-(const D&a,const D&b){return {a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
D operator+(const D&a,const D&b){return {a[0]+b[0],a[1]+b[1],a[2]+b[2]};}
double dot(const D&a,const D&b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
D cross(const D&a,const D&b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
double maxabs(const D&v){return max({abs(v[0]),abs(v[1]),abs(v[2])});}
template<typename T> T read1(istream& f){T t;f.read((char*)&t,sizeof(t));if(!f)throw runtime_error("Short file");return t;}
template<typename T> void readv(istream&f,vector<T>&a,u n){a.resize(n);if(n)f.read((char*)a.data(),sizeof(T)*n);if(!f)throw runtime_error("Missing data");}
constexpr double eps=.000048;
struct Bounds{
 D l{1e9,1e9,1e9},h{-1e9,-1e9,-1e9};
 void include(const D&a){for(int i=0;i<3;i++){l[i]=min(l[i],a[i]);h[i]=max(h[i],a[i]);}}
 bool test(const Bounds&b,const D&d0,const D&d1)const{
  for(int i=0;i<3;i++)if(h[i]+eps<b.l[i]+min(d0[i],d1[i])||l[i]-eps>b.h[i]+max(d0[i],d1[i]))return false;
  return true;
 }
};
struct T { u i[3]; };
struct Node{Bounds box;u offset=0,n=0,left=0,right=0;};
struct Mesh {
 vector<D> p;
 vector<T> triangles;
 vector<Node> bvh;
 Bounds box;
 u group=0;string name;
 Bounds bound(const T&t)const{Bounds b;for(u v:t.i)b.include(p[v]);return b;}
 D sum(const T&t)const{return p[t.i[0]]+p[t.i[1]]+p[t.i[2]];}
 u partition(u l,u r){
  u id=u(bvh.size());bvh.emplace_back();Bounds b,c;
  for(u i=l;i<r;i++){auto&t=triangles[i];for(u k:t.i)b.include(p[k]);c.include(sum(t));}
  bvh[id].box=b;bvh[id].n=r-l;bvh[id].offset=l;
  if(r-l>7){
   D dif=c.h-c.l;int j=dif[1]>dif[0]?1:0;if(dif[2]>dif[j])j=2;
   u k=(l+r)/2;
   nth_element(triangles.begin()+l,triangles.begin()+k,triangles.begin()+r,[&](const T&a,const T&o){return sum(a)[j]<sum(o)[j];});
   u a=partition(l,k),t=partition(k,r);bvh[id].left=a;bvh[id].right=t;
  }
  return id;
 }
 void init(){if(bvh.empty()){bvh.reserve(triangles.size()/2+2);partition(0,u(triangles.size()));}}
};
struct Interval{
 double lo=0.,hi=1.;
 bool clip(double l,double h,double vel){
  if(abs(vel)<1.e-15)return l<=0.&&h>=0.;
  double a=l/vel,b=h/vel;if(a>b)swap(a,b);
  lo=max(lo,a);hi=min(hi,b);return hi>=lo;
 }
};
struct Sweep{
 D d0,d1,delta;bool orthogonal; // the envelope is wider than a single displacement
 Sweep(const D&a,const D&b):d0(a),d1(b),delta(b-a){
  int n=0;for(int i=0;i<3;i++)n+=abs(delta[i])>eps;orthogonal=n>=2;
 }
 bool pass(const Bounds&a,const Bounds&b)const{
  if(!a.test(b,d0,d1))return false;
  if(orthogonal)return true;
  Interval f;
  for(int i=0;i<3;i++)if(!f.clip(a.l[i]-b.h[i]-d0[i]-eps,a.h[i]-b.l[i]-d0[i]+eps,delta[i]))return false;
  return true;
 }
 bool triangles(const D*a,const D*b,Interval&f)const{
  D ea[3]={a[1]-a[0],a[2]-a[1],a[0]-a[2]},eb[3]={b[1]-b[0],b[2]-b[1],b[0]-b[2]};
  D na=cross(ea[0],ea[1]),nb=cross(eb[0],eb[1]);
  auto axis=[&](const D&n){
   double w=dot(n,n);if(w<1.e-31)return true;
   double u0=dot(n,a[0]),u1=dot(n,a[1]),u2=dot(n,a[2]),v0=dot(n,b[0]),v1=dot(n,b[1]),v2=dot(n,b[2]);
   double err=eps*sqrt(w);
   double l=min({u0,u1,u2})-max({v0,v1,v2})-dot(d0,n)-err;
   double h=max({u0,u1,u2})-min({v0,v1,v2})-dot(d0,n)+err;
   if(orthogonal){
    double low=0,high=0;
    for(int j=0;j<3;j++){double q=delta[j]*n[j];low+=min(q,0.);high+=max(q,0.);}
    return h>=low&&l<=high;
   }
   return f.clip(l,h,dot(delta,n));
  };
  if(!axis(na)||!axis(nb))return false;
  for(auto&x:ea)for(auto&y:eb)if(!axis(cross(x,y)))return false;
  // Additional valid axes, in particular for a coplanar pair.
  for(auto&x:ea)if(!axis(cross(x,na)))return false;
  for(auto&y:eb)if(!axis(cross(y,nb)))return false;
  return true;
 }
};
uint64_t visits=0,narrow=0;
bool overlap(const Mesh&a,u i,const Mesh&b,u j,const Sweep&motion,Interval&res){
 ++visits;auto&x=a.bvh[i];auto&y=b.bvh[j];
 if(!motion.pass(x.box,y.box))return false;
 if(x.left && (!y.left||x.n>=y.n))return overlap(a,x.left,b,j,motion,res)||overlap(a,x.right,b,j,motion,res);
 if(y.left)return overlap(a,i,b,y.left,motion,res)||overlap(a,i,b,y.right,motion,res);
 for(u l=x.offset;l<x.offset+x.n;l++){
  auto&q=a.triangles[l];auto ab=a.bound(q);
  if(!motion.pass(ab,y.box))continue;
  D p1[]={a.p[q.i[0]],a.p[q.i[1]],a.p[q.i[2]]};
  for(u k=y.offset;k<y.offset+y.n;k++){
   auto&r=b.triangles[k];auto bb=b.bound(r);
   if(!motion.pass(ab,bb))continue;
   D p2[]={b.p[r.i[0]],b.p[r.i[1]],b.p[r.i[2]]};
   Interval p;++narrow;
   if(motion.triangles(p1,p2,p)){res=p;return true;}
  }
 }
 return false;
}
#ifndef GLOBUS_TEST
int main(int argc,char**argv)try{
 if(argc<3)throw runtime_error("sweep [scene.bin] [path prefix]");
 auto time0=chrono::steady_clock::now();
 ifstream fi(argv[1],ios::binary);
 const u header=read1<u>(fi);
 if(header!=0x61746364 && header!=0x61746365)throw runtime_error("Bad header");
 const bool tied=(header==0x61746365);
 u no=read1<u>(fi),nt=read1<u>(fi),ng=read1<u>(fi),frame=read1<u>(fi);double jitter=read1<double>(fi);
 vector<u> knots;readv(fi,knots,nt);
 vector<vector<D>> moves(ng);for(auto&d:moves)readv(fi,d,nt);
 vector<Mesh> parts(no);uint64_t faces=0;
 for(auto&m:parts){
  u n=read1<u>(fi);m.group=read1<u>(fi);u nv=read1<u>(fi),nf=read1<u>(fi);
  m.name.resize(n);fi.read(m.name.data(),n);readv(fi,m.p,nv);readv(fi,m.triangles,nf);
  faces+=nf;for(auto&v:m.p)m.box.include(v);
 }
 ofstream out(string(argv[2])+"_contacts.csv",ios::binary);out<<"\xEF\xBB\xBF" "start_permille,end_permille,A,B,independent_box,first_tested_pair_fraction_min,fraction_max\n";
 cout<<"F "<<frame<<" / "<<no<<" parts / "<<faces<<" triangles / "<<ng<<" groups / "<<nt<<" knots\n"<<flush;
 uint64_t ok=0,box=0,maybe=0,potential=0,all=0;
 for(u a=0;a<ng;a++)for(u b=a+1;b<ng;b++)for(u j=0;j+1<nt;j++){
  D p=moves[b][j]-moves[a][j],q=moves[b][j+1]-moves[a][j+1];
  if(maxabs(q-p)<.00012)continue;
  Sweep motion(p,q);
  // View 8 and 16: single shared scalar slider, including a diagonal polar displacement.
  if(nt==2 || tied)motion.orthogonal=false;
  for(auto&first:parts)if(first.group==a && !first.triangles.empty())for(auto&second:parts)if(second.group==b && !second.triangles.empty()){
   ++all;
   if(!motion.pass(first.box,second.box))continue;
   ++potential;first.init();second.init();
   Interval res;
   if(motion.orthogonal)box++;
   if(overlap(first,0,second,0,motion,res)){
    out<<knots[j]<<','<<knots[j+1]<<",\""<<first.name<<"\",\""<<second.name<<"\","<<motion.orthogonal<<','<<res.lo<<','<<res.hi<<'\n';
    if(maybe<12)cout<<"CHECK "<<knots[j]<<'-'<<knots[j+1]<<" "<<first.name<<" & "<<second.name<<" / "<<res.lo<<endl;
    ++maybe;
   }else ++ok;
  }
 }
 ofstream js(string(argv[2])+".json");double tm=chrono::duration<double>(chrono::steady_clock::now()-time0).count();
 js<<"{ \"coupled_smoothstep\": "<<(tied?"true":"false")<<", \"frame\": "<<frame<<", \"objects\": "<<no<<", \"triangles\": "<<faces<<", \"matrix_noise_mm\": "<<jitter<<", \"projection_epsilon_mm\": "<<eps<<", \"groups\": "<<ng<<", \"knots_permille\": [";
 for(u j=0;j<nt;j++)js<<(j?", ":"")<<knots[j];
 js<<"], \"relative_pairs_intervals\": "<<all<<", \"boxes_tested\": "<<potential<<", \"separable_motion_boxes\": "<<box<<", \"clear\": "<<ok<<", \"candidates\": "<<maybe<<", \"visited_nodes\": "<<visits<<", \"narrow_tests\": "<<narrow<<", \"elapsed_s\": "<<tm<<" }\n";
 cout<<"CANDIDATES "<<maybe<<" / "<<potential<<" AABB, "<<narrow<<" triangle tests. Time "<<tm<<" s\n";
 return 0;
}catch(const exception&e){cerr<<e.what()<<'\n';return 1;}
#endif
