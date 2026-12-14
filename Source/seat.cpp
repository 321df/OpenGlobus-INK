// Evaluated static inspection. Complement surface intersection tests with:
// • enclosed connected components inside closed hosts, assuming no surface crossings
// • bounded closest distance between visible objects for support inspection.
// A close pair may be a gear mesh or an engraving; proximity alone does NOT prove a joint.
#define GLOBUS_TEST
#include "sweep.cpp"
#include <unordered_map>
#include <numeric>
#include <cmath>
D scale(D a,double k){return {a[0]*k,a[1]*k,a[2]*k};}
double len2(D a){return dot(a,a);}
double boxdist(const Bounds&a,const Bounds&b){
 double r=0;
 for(int i=0;i<3;i++){double q=max({a.l[i]-b.h[i],b.l[i]-a.h[i],0.});r+=q*q;}
 return r;
}
bool contains(const Bounds&a,const Bounds&b){
 for(int i=0;i<3;i++)if(a.l[i]>b.l[i]+eps||a.h[i]+eps<b.h[i])return false;
 return true;
}
struct Unite{
 vector<u> p;
 Unite(u n):p(n){iota(p.begin(),p.end(),0);}
 u find(u x){while(x!=p[x]){p[x]=p[p[x]];x=p[x];}return x;}
 void link(u a,u b){a=find(a);b=find(b);if(a!=b)p[b]=a;}
};
struct Part{Bounds box;D at{};u id=0;};
struct Body:Mesh{
 vector<Part> parts;bool closed=true;
 uint64_t tiny=0;
 void analyse(){
  Unite grp(u(p.size()));
  unordered_map<uint64_t,uint32_t>sum;
  sum.reserve(triangles.size()*2+8);
  for(auto&t:triangles){
   auto x=p[t.i[0]],y=p[t.i[1]],z=p[t.i[2]];
   if(len2(cross(y-x,z-x))<1.e-24)++tiny;
   for(u j=0;j<3;j++){
    u a=t.i[j],b=t.i[(j+1)%3];if(a==b)closed=false;
    grp.link(a,b);auto key=(uint64_t(min(a,b))<<32)|max(a,b);sum[key]+=a<b?1:65536;
   }
  }
  for(const auto&[k,v]:sum)if(v!=65537){closed=false;break;}
  vector<int> labels(p.size(),-1);
  for(u k=0;k<p.size();k++)box.include(p[k]);
  for(auto&t:triangles){
   u g=grp.find(t.i[0]);
   if(labels[g]<0){
    labels[g]=int(parts.size());Part item;item.id=g;
    item.at=scale(p[t.i[0]],.25761)+scale(p[t.i[1]],.34641)+scale(p[t.i[2]],.39598);parts.push_back(item);
   }
   for(u k:t.i)parts[labels[g]].box.include(p[k]);
  }
  if(triangles.empty())closed=false;
 }
 int trace(u i,const D&org,const D&v,bool&amb)const{
  auto&nd=bvh[i];double mn=0.,mx=1e30;
  for(int j=0;j<3;j++){
   double l=(nd.box.l[j]-org[j])/v[j],h=(nd.box.h[j]-org[j])/v[j];
   mn=max(mn,min(l,h));mx=min(mx,max(l,h));if(mn>mx+1.e-10)return 0;
  }
  if(nd.left)return trace(nd.left,org,v,amb)+trace(nd.right,org,v,amb);
  int count=0;
  for(u k=nd.offset;k<nd.offset+nd.n;k++){
   auto&t=triangles[k];auto&a=p[t.i[0]];auto e=p[t.i[1]]-a,f=p[t.i[2]]-a;
   D h=cross(v,f);double det=dot(e,h);if(abs(det)<1.e-14)continue;
   D s=org-a,q=cross(s,e);
   double l=dot(s,h)/det;double r=dot(v,q)/det,h0=dot(f,q)/det;
   if(l< -1.e-10||r< -1.e-10||l+r>1.+1.e-10||h0<0)continue;
   if(min({l,r,1-l-r})<1.e-8)amb=true;
   count++;
  }
  return count;
 }
 bool inside(D org){
  init();
  int votes=0;
  for(auto ray:{D{1.,.337925,.762618},D{-.16143,1.,.90872},D{.41528,-.43837,1.}}){
   bool amb=false;int r=trace(0,org,ray,amb);if(!amb)return (r%2)!=0;
   votes+=r%2;
  }
  return votes>1;
 }
};
double pointTriangle(const D&x,const D*b){
 // Exact distance to a planar triangle via its interior or three boundary segments.
 D p=x-b[0],q=b[1]-b[0],r=b[2]-b[0];
 D normal=cross(q,r);double norm2=dot(normal,normal);
 if(norm2>1.e-26){
  double ka=dot(normal,cross(p,r)),kb=dot(normal,cross(q,p));
  if(ka>=0&&kb>=0&&ka+kb<=norm2){double k=dot(normal,p);return k*k/norm2;}
 }
 double dsq=1e30;
 for(int j=0;j<3;j++){
  D d=b[(j+1)%3]-b[j],delta=x-b[j];double t=dot(d,d);
  if(t>1e-30)delta=delta-scale(d,clamp(dot(delta,d)/t,0.,1.));
  dsq=min(dsq,len2(delta));
 }
 return dsq;
}
double triDistance(D*a,D*b){
 double best=1e30;
 for(u j=0;j<3;j++)best=min({best,pointTriangle(a[j],b),pointTriangle(b[j],a)});
 for(int i=0;i<3;i++)for(int j=0;j<3;j++){
  D w=b[j]-a[i],x=a[(i+1)%3]-a[i],y=b[(j+1)%3]-b[j];
  D n=cross(x,y);double den=dot(n,n);if(den<1e-27)continue;
  double a0=dot(n,cross(w,y)),b0=dot(n,cross(w,x));
  if(a0>0&&a0<den&&b0>0&&b0<den){double s=dot(w,n);best=min(best,s*s/den);}
 }
 return best;
}
uint64_t work=0;
struct Pair{
 double limit=0.,minimum=0.;
 bool close(const Body&a,u i,const Body&b,u j){
  auto&x=a.bvh[i];auto&y=b.bvh[j];
  if(boxdist(x.box,y.box)>limit)return false;
  if(x.left && (!y.left||x.n>=y.n)){
   u c=x.left,d=x.right;
   if(boxdist(a.bvh[c].box,y.box)>boxdist(a.bvh[d].box,y.box))swap(c,d);
   return close(a,c,b,j)||close(a,d,b,j);
  }
  if(y.left)return close(b,j,a,i);
  for(u l=x.offset;l<x.offset+x.n;l++){
   auto&q=a.triangles[l];auto ab=a.bound(q);if(boxdist(ab,y.box)>limit)continue;
   D g[]={a.p[q.i[0]],a.p[q.i[1]],a.p[q.i[2]]};
   for(u k=y.offset;k<y.offset+y.n;k++){
    auto&r=b.triangles[k];if(boxdist(ab,b.bound(r))>limit)continue;
    D h[]={b.p[r.i[0]],b.p[r.i[1]],b.p[r.i[2]]};
    ++work;double ds=triDistance(g,h);if(ds>=limit)continue;
    limit=ds;if(ds<=minimum)return true;
   }
  }
  return false;
 }
};
int main(int argc,char**argv)try{
 if(argc<3)throw runtime_error("seat [scene.bin] [target prefix] [gap_mm=.4]");
 string dest=argv[2];double gap=argc>3?stod(argv[3]):.4;
 auto start=chrono::steady_clock::now();ifstream f(argv[1],ios::binary);
 if(read1<u>(f)!=0x61746364)throw runtime_error("Wrong header");
 u count=read1<u>(f),nt=read1<u>(f),ng=read1<u>(f),fr=read1<u>(f);
 f.seekg(8+nt*4+ng*nt*24,ios::cur);
 vector<Body> items(count);uint64_t nf=0,non=0,deg=0,nc=0;
 for(auto&x:items){
  u n=read1<u>(f);x.group=read1<u>(f);u np=read1<u>(f),nst=read1<u>(f);
  x.name.resize(n);f.read(x.name.data(),n);readv(f,x.p,np);readv(f,x.triangles,nst);
  x.analyse();nf+=nst;non+=!x.closed;nc+=x.parts.size();deg+=x.tiny;
 }
 cout<<"READ "<<nf<<" triangles, "<<nc<<" components, "<<non<<" non-solid objects, "<<deg<<" microfaces"<<endl;
 ofstream enclosed(dest+"_inside.csv",ios::binary),links(dest+"_adjacent.csv",ios::binary),info(dest+"_parts.csv",ios::binary);
 enclosed<<"\xEF\xBB\xBF" "inside,host,component\n";links<<"\xEF\xBB\xBF" "body_A,body_B,upper_or_exact_mm,upper_only\n";
 info<<"\xEF\xBB\xBF" "name,triangles,components,oriented_closed,zero_area_triangles\n";
 uint64_t rays=0,hits=0,broad=0,close=0,solid=0;
 for(auto&o:items){
  info<<'"'<<o.name<<"\","<<o.triangles.size()<<','<<o.parts.size()<<','<<o.closed<<','<<o.tiny<<'\n';
  for(auto&x:o.parts)for(auto&host:items){
   if(&host==&o||!host.closed||!contains(host.box,x.box))continue;
   ++rays;if(host.inside(x.at)){
    enclosed<<'"'<<o.name<<"\",\""<<host.name<<"\","<<x.id<<'\n';
    if(hits++<14)cout<<"ENCLOSED "<<o.name<<" in "<<host.name<<endl;
    if(o.closed)++solid;
   }
  }
 }
 cout<<"CONTAINMENT "<<hits<<" of "<<rays<<" rays"<<endl;enclosed.close();info.close();
 if(gap>0)for(u i=0;i<count;i++){
  auto&a=items[i];if(a.triangles.empty())continue;
  for(u j=i+1;j<count;j++){
   auto&b=items[j];if(b.triangles.empty()||boxdist(a.box,b.box)>gap*gap)continue;
   ++broad;a.init();b.init();Pair test{gap*gap,.084*.084};test.close(a,0,b,0);
   if(test.limit<gap*gap){
    ++close;links<<'"'<<a.name<<"\",\""<<b.name<<"\","<<sqrt(test.limit)<<','<<(test.limit<=test.minimum)<<'\n';
   }
  }
  if(i%400==0)cout<<"BODY "<<i<<" / "<<count<<" distance tests "<<work<<endl;
 }
 double t=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 ofstream report(dest+".json");
 report<<"{\"frame\":"<<fr<<",\"objects\":"<<count<<",\"triangles\":"<<nf<<",\"components\":"<<nc<<",\"closed_hosts\":"<<count-non<<",\"degenerate_triangles\":"<<deg<<",\"rays\":"<<rays<<",\"enclosed\":"<<hits<<",\"solid_in_solid\":"<<solid<<",\"proximity_mm\":"<<gap<<",\"broad\":"<<broad<<",\"close\":"<<close<<",\"distance_tests\":"<<work<<",\"elapsed_s\":"<<t<<"}\n";
 cout<<"TOTAL "<<t<<"s; adjacent "<<close<<" pairs of "<<broad<<" tested"<<endl;
 return 0;
}catch(const exception&e){cerr<<e.what()<<endl;return 1;}
