// Directional blocking graph of world-space triangle surfaces. Moving i along +d.
// For every triangle pair we intersect the SAT intervals over the entire linear stroke.
// This includes the 2 face normals, 9 edge cross axes and extra coplanar edge tests.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdlib>
using namespace std;
struct V {
 double u[3];
 double& operator[](int k){return u[k];}
 double operator[](int k)const{return u[k];}
 V operator-(V v)const{return {u[0]-v[0],u[1]-v[1],u[2]-v[2]};}
 double dot(V p) const{return u[0]*p[0]+u[1]*p[1]+u[2]*p[2];}
 V cross(V p) const{return {u[1]*p[2]-u[2]*p[1],u[2]*p[0]-u[0]*p[2],u[0]*p[1]-u[1]*p[0]};}
};
struct Box{
 V a={1e9,1e9,1e9},b={-1e9,-1e9,-1e9};
 void touch(V v){for(int k=0;k<3;k++){a[k]=min(a[k],v[k]);b[k]=max(b[k],v[k]);}}
 bool overlaps(const Box& t,int d,double L)const {
  for(int k=0;k<3;k++) if (a[k]>t.b[k]+1.e-8 || b[k]+(k==d?L:0.)<t.a[k]-1.e-8)return false;
  return true;
 }
};
struct Tri{int v[3];};
struct Node{Box bx;int left=-1,right=-1,st,en;};
struct Mesh{
 vector<Node> b;vector<Tri> tri;vector<V> p;
 int build(int a,int z){
  int n=(int)b.size();b.emplace_back();Box box;
  for(int i=a;i<z;i++)for(int k:tri[i].v)box.touch(p[k]);
  b[n].bx=box;b[n].st=a;b[n].en=z;
  if(z-a>5){
   V ext=box.b-box.a;int k=(ext[0]<ext[1]);if(ext[k]<ext[2])k=2;
   int m=(a+z)/2;
   nth_element(tri.begin()+a,tri.begin()+m,tri.begin()+z,[&](Tri s, Tri t){
    return p[s.v[0]][k]+p[s.v[1]][k]+p[s.v[2]][k]<p[t.v[0]][k]+p[t.v[1]][k]+p[t.v[2]][k];});
   int l=build(a,m),r=build(m,z);b[n].left=l;b[n].right=r;
  }return n;
 }
};
const int N=4759;
Mesh M[N+1];
inline bool sep(const V* a,const V* b,int d,V v,double &lo,double &hi){
 double l=v.dot(v);if(l<1.e-35)return false;
 double x=a[0].dot(v),y=a[1].dot(v),z=a[2].dot(v);
 double u=b[0].dot(v),w=b[1].dot(v),h=b[2].dot(v);
 double e=1.e-9*sqrt(l),mn=min({u,w,h})-max({x,y,z})-e,mx=max({u,w,h})-min({x,y,z})+e;
 if(v[d]==0.)return mn>0||mx<0;
 if(v[d]<0)swap(mn,mx);
 lo=max(lo,mn/v[d]);hi=min(hi,mx/v[d]);return lo>hi;
}
inline bool hit(V* a,V* b,int d,double L){
 double lo=0.,hi=L;
 for(int k=0;k<3;k++)if(sep(a,b,d,{double(k==0),double(k==1),double(k==2)},lo,hi))return false;
 V s[3]={a[1]-a[0],a[2]-a[1],a[0]-a[2]},t[3]={b[1]-b[0],b[2]-b[1],b[0]-b[2]};
 V m=s[0].cross(s[1]),n=t[0].cross(t[1]);
 if(sep(a,b,d,m,lo,hi)||sep(a,b,d,n,lo,hi))return false;
 for(V e:s)for(V f:t)if(sep(a,b,d,e.cross(f),lo,hi))return false;
 for(V e:s)if(sep(a,b,d,m.cross(e),lo,hi))return false;
 for(V e:t)if(sep(a,b,d,n.cross(e),lo,hi))return false;
 return true;
}
bool test(const Mesh& a,const Mesh& b,int d,double L,int i=0,int j=0){
 const Node &s=a.b[i],&t=b.b[j];
 if(!s.bx.overlaps(t.bx,d,L))return false;
 if(s.left<0&&t.left<0){
  for(int r=s.st;r<s.en;r++){
   const auto *p=a.tri[r].v;V x[3]={a.p[p[0]],a.p[p[1]],a.p[p[2]]};
   for(int f=t.st;f<t.en;f++){
    const auto *q=b.tri[f].v;V y[3]={b.p[q[0]],b.p[q[1]],b.p[q[2]]};
    if(hit(x,y,d,L))return true;
   }
  }return false;
 }
 if(t.left<0||(s.left>=0&&s.en-s.st>=t.en-t.st))return test(a,b,d,L,s.left,j)||test(a,b,d,L,s.right,j);
 return test(a,b,d,L,i,t.left)||test(a,b,d,L,i,t.right);
}
int main(int argc,char**argv){
 auto in=fopen(argc>2?argv[2]:"geometry.bin","rb");if(!in)return 2;
 for(int id=1;id<=N;id++){
  int k,n,t;if(fread(&k,4,1,in)!=1||k!=id)return 3;
  fread(&n,4,1,in);fread(&t,4,1,in);
  auto& a=M[id];a.p.resize(n);a.tri.resize(t);a.b.reserve(t);
  fread(a.p.data(),sizeof(V),n,in);fread(a.tri.data(),sizeof(Tri),t,in);
 }fclose(in);puts("read ok");fflush(stdout);
 atomic<int> next(1);vector<thread> pool;
 for(int k=0;k<10;k++)pool.emplace_back([&]{for(int i;(i=next++)<=N;)M[i].build(0,int(M[i].tri.size()));});
 for(auto&t:pool)t.join();pool.clear();next=1;
 puts("bvh ok");fflush(stdout);
 if(argc>1){ // Finite swept pair test. Input uses positive axis, swap i,j for negative.
  int i,j,d;double L;auto f=fopen(argv[1],"r");if(!f)return 4;
  struct R{int i,j,d;double L;};vector<R> rows;while(fscanf(f,"%d %d %d %lf",&i,&j,&d,&L)==4)rows.push_back({i,j,d,L});fclose(f);
  vector<char> fail(rows.size());next=0;
  for(int k=0;k<10;k++)pool.emplace_back([&]{for(int r;(r=next++)<int(rows.size());){auto a=rows[r];fail[r]=test(M[a.i],M[a.j],a.d,a.L);}});
  for(auto&t:pool)t.join();auto out=fopen("hits.txt","w");
  for(int r=0;r<int(rows.size());r++)if(fail[r])fprintf(out,"%d %d %d %.9f\n",rows[r].i,rows[r].j,rows[r].d,rows[r].L);
  fclose(out);printf("checked %zu, %d hits\n",rows.size(),int(count(fail.begin(),fail.end(),1)));return 0;
 }
 vector<unsigned char> flags((N+1)*(N+1),0);
 for(int k=0;k<10;k++)pool.emplace_back([&]{
  for(int i;(i=next++)<=N;){
   for(int j=1;j<=N;j++)if(j!=i){unsigned mask=0;for(int d=0;d<3;d++)if(test(M[i],M[j],d,520.))mask|=(1<<d);
    if(mask&&test(M[i],M[j],0,0.))mask|=8;
    flags[i*(N+1)+j]=mask;
   }
   if(i%500==0){printf("%d\n",i);fflush(stdout);}
  }
 });
 for(auto&t:pool)t.join();auto out=fopen("blocks.bin","wb");fwrite(flags.data(),1,flags.size(),out);fclose(out);puts("done");
}
