// Continuous separation test on evaluated gear surfaces.
// No base-cylinder surrogate and no interpolation through a sampled gap map.
// Each interval is enclosed in (a,b,b-r*a) and narrowed by adaptive bisection.
// A separating plane is FIXED over the interval. Taylor's theorem bounds the
// rotation remainder by radius*theta^2/2. All projections use world millimetres.
#define main atlas_static_flanks_cli
#include "flanks.cpp"
#undef main
#include <array>
#include <sstream>
struct Q {double a,b;};
struct BoxAB {
 double a0=1e30,a1=-1e30,b0=1e30,b1=-1e30,l0=1e30,l1=-1e30;
 void add(Q q,double r){
  a0=min(a0,q.a);a1=max(a1,q.a);b0=min(b0,q.b);b1=max(b1,q.b);
  double g=q.b-r*q.a;l0=min(l0,g);l1=max(l1,g);
 }
};
struct Vertex {D x,v;double radius;};
struct Gear {
 Rotor& rotor;vector<double> radius;vector<Vertex> e;
 double rmax=0;
 Gear(Rotor& a):rotor(a),radius(a.p.size()),e(a.p.size()){
  for(u i=0;i<a.p.size();i++){radius[i]=norm(a.A[i])+1.e-10;rmax=max(rmax,radius[i]);}
 }
 void at(double t){
  rotor.setAngle(t);
  double c=cos(t),s=sin(t);
  for(u i=0;i<e.size();i++)e[i]={rotor.p[i],mul(rotor.B[i],c)-mul(rotor.A[i],s),radius[i]};
 }
};
struct Continuous {
 Gear a,b;
 const double ratio;
 const vector<Q>& q;
 uint64_t calls=0,blocks=0,unsure=0,pairs=0,visited=0,substeps=0;
 unsigned deepest=0;double da=0,db=0,dr=0,pad=0;
 double first0=-1,first1=-1;
 unsigned failA=0,failB=0;
 Continuous(Rotor&aa,Rotor&bb,double r,const vector<Q>&p):a(aa),b(bb),ratio(r),q(p){}
 bool apart(const Vertex*va[3],const Vertex*vb[3],const D&n)const{
  const double r2=dot(n,n);if(r2<1.e-28)return false;
  const double len=sqrt(r2),tol=(eps+1.e-9)*len;
  // Fast global-radius screen. If this fails, retain correlation between
  // shaft angles rather than adding the full independent displacements.
  double x[3],y[3],lx=1e100,hx=-1e100,ly=1e100,hy=-1e100;
  for(int i=0;i<3;i++){
   x[i]=dot(va[i]->x,n);y[i]=dot(vb[i]->x,n);
   lx=min(lx,x[i]);hx=max(hx,x[i]);ly=min(ly,y[i]);hy=max(hy,y[i]);
  }
  const double gap=max(lx-hy,ly-hx);
  if(gap<=tol)return false;
  if(gap>pad*len)return true;
  double u[3],v[3],rx[3],ry[3];
  const double sign=lx>hy?1.:-1.;
  for(int i=0;i<3;i++){
   u[i]=dot(n,va[i]->v);v[i]=dot(n,vb[i]->v);
   rx[i]=.5*len*da*da*va[i]->radius;
   ry[i]=.5*len*db*db*vb[i]->radius;
  }
  for(int i=0;i<3;i++)for(int j=0;j<3;j++){
   // u*delta(a)-v*delta(b)=(u-r*v)*delta(a)-v*delta(b-r*a)
   double err=min(da*abs(u[i])+db*abs(v[j]),da*abs(u[i]-ratio*v[j])+dr*abs(v[j]));
   if(sign*(x[i]-y[j])<=tol+rx[i]+ry[j]+err)return false;
  }
  return true;
 }
 bool clear_tri(const T&i,const T&j){
  ++pairs;
  const Vertex *pa[3],*pb[3];
  D ea[3],eb[3];
  for(int k=0;k<3;k++){pa[k]=&a.e[i.i[k]];pb[k]=&b.e[j.i[k]];}
  for(int k=0;k<3;k++){ea[k]=pa[(k+1)%3]->x-pa[k]->x;eb[k]=pb[(k+1)%3]->x-pb[k]->x;}
  const auto na=cross(ea[0],ea[1]),nb=cross(eb[0],eb[1]);
  if(apart(pa,pb,na)||apart(pa,pb,nb))return true;
  for(auto&x:ea)for(auto&y:eb)if(apart(pa,pb,cross(x,y)))return true;
  for(auto&x:ea)if(apart(pa,pb,cross(x,na)))return true;
  for(auto&y:eb)if(apart(pa,pb,cross(y,nb)))return true;
  return false;
 }
 bool far(const Bounds&A,const Bounds&B)const{
  for(int i=0;i<3;i++)if(A.h[i]+pad<B.l[i]||B.h[i]+pad<A.l[i])return true;
  return false;
 }
 bool visit(u i,u j){
  visited++;const auto&A=a.rotor.bvh[i];const auto&B=b.rotor.bvh[j];
  if(far(A.box,B.box))return true;
  if(A.left&&(!B.left||A.n>=B.n))return visit(A.left,j)&&visit(A.right,j);
  if(B.left)return visit(i,B.left)&&visit(i,B.right);
  for(u s=A.offset;s<A.offset+A.n;s++){
   const auto&x=a.rotor.triangles[s];auto bb=a.rotor.bound(x);
   if(far(bb,B.box))continue;
   for(u t=B.offset;t<B.offset+B.n;t++){
    const auto&y=b.rotor.triangles[t];if(far(bb,b.rotor.bound(y)))continue;
    if(!clear_tri(x,y)){failA=s;failB=t;return false;}
   }
  }
  return true;
 }
 bool safe(const BoxAB&h){
  double ac=(h.a0+h.a1)*.5,bc=(h.b0+h.b1)*.5;
  da=max(ac-h.a0,h.a1-ac)+1.e-12;db=max(bc-h.b0,h.b1-bc)+1.e-12;
  double k=bc-ratio*ac;dr=max(k-h.l0,h.l1-k)+1.e-11;
  pad=eps+da*a.rmax+db*b.rmax+1.e-9;
  if(pad>.3)return false;
  ++calls;a.at(ac);b.at(bc);
  if(!visit(0,0))return false;
  ++blocks;return true;
 }
 void half(Q x,Q y,double i,double j,unsigned d){
  if(unsure>4)return;
  ++substeps;deepest=max(deepest,d);
  BoxAB h;h.add(x,ratio);h.add(y,ratio);
  if(safe(h))return;
  if(d>=24){
   ++unsure;
   if(first0<0){first0=i;first1=j;}
   return;
  }
  Q m={(x.a+y.a)/2,(x.b+y.b)/2};
  half(x,m,i,(i+j)*.5,d+1);half(m,y,(i+j)*.5,j,d+1);
 }
 void run(u l,u r){
  if(unsure>4)return;
  if(r-l==1){half(q[l],q[r],l,r,0);return;}
  BoxAB h;
  for(u i=l;i<=r;i++)h.add(q[i],ratio);
  if(safe(h))return;
  u m=(l+r)/2;run(l,m);run(m,r);
 }
};
using Angles=array<double,27>;
struct Axis {unsigned id;Angles a,b;};
int main(int argc,char**argv)try{
 if(argc!=5&&argc!=6)throw runtime_error("land_sweep gears.bin weights.txt positions.bin result_prefix [single_id]");
 auto start=chrono::steady_clock::now();
 ifstream f(argv[1],ios::binary);
 if(read1<u>(f)!=0x5a475234)throw runtime_error("Wrong header");
 u ng=read1<u>(f),nc=read1<u>(f);vector<Rotor> gears(ng);
 for(auto&g:gears)g.load(f);
 vector<Scan> all(nc);for(auto&i:all)i.load(f);
 bool ideal=string(argv[2])=="ideal";vector<Axis> links;vector<Angles> states;
 if(ideal){
  for(unsigned k=1;k<=nc;k++){Axis w{};w.id=k;links.push_back(w);}
 }else{
  ifstream rows(argv[2]);Axis line{};
  while(rows>>line.id){for(double&x:line.a)rows>>x;for(double&x:line.b)rows>>x;if(!rows)throw runtime_error("bad weights");links.push_back(line);}
  ifstream pose(argv[3],ios::binary|ios::ate);
  if(!pose||pose.tellg()<1||size_t(pose.tellg())%sizeof(Angles)!=0||links.size()!=29)throw runtime_error("missing poses or weights");
  auto n=u(size_t(pose.tellg())/sizeof(Angles));pose.seekg(0);readv(pose,states,n);
 }
 string dest=argv[4];int choice=argc==6?stoi(argv[5]):0;
 ofstream out(dest+".csv");if(!out)throw runtime_error("no output");
 out<<"id,input_intervals,certified_boxes,rotations,substeps,deepest,bvh_visits,triangle_tests,unresolved,first_from,first_to,elapsed_s\n"<<setprecision(13);
 unsigned count=0,unresolved=0;uint64_t boxes=0,tris=0;
 for(auto&link:links){
  if(choice&&link.id!=unsigned(choice))continue;
  auto&t=all.at(link.id-1);auto&a=gears[t.first];auto&b=gears[t.second];
  auto t0=chrono::steady_clock::now();vector<Q> q;
  if(ideal)q={{0.,0.},{2*pi/t.z,2*pi*t.relative/t.z}};
  else {
   q.reserve(states.size());
   for(auto&row:states){double x=0,y=0;for(u i=0;i<row.size();i++){x+=row[i]*link.a[i];y+=row[i]*link.b[i];}q.push_back({x,y});}
  }
  Continuous c(a,b,t.relative,q);c.run(0,u(q.size()-1));++count;
  double elapsed=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
  boxes+=c.blocks;tris+=c.pairs;
  out<<link.id<<','<<q.size()-1<<','<<c.blocks<<','<<c.calls<<','<<c.substeps<<','<<c.deepest<<','<<c.visited<<','<<c.pairs<<','<<c.unsure<<','<<c.first0<<','<<c.first1<<','<<elapsed<<endl;
  if(c.unsure)++unresolved;
  if(c.unsure||!ideal||count%20==0)cout<<"EDGE "<<link.id<<" blocks "<<c.blocks<<" triangles "<<c.pairs<<" unresolved "<<c.unsure<<" index "<<c.first0<<" time "<<elapsed<<endl;
 }
 if(!count)throw runtime_error("no pairs tested");
 double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 ofstream report(dest+".json");
 report<<"{\"scope\":\""<<(ideal?"one tooth pitch from reference":"linear interpolation of exported joint radians")<<"\",\"pairs\":"<<count<<",\"ticks\":"<<(ideal?2:states.size())<<",\"certified_intervals\":"<<boxes<<",\"triangles\":"<<tris<<",\"unresolved_pairs\":"<<unresolved<<",\"eps_mm\":"<<eps<<",\"elapsed_s\":"<<sec<<"}\n";
 cout<<"SUMMARY "<<count<<" pairs "<<unresolved<<" unresolved "<<sec<<" s"<<endl;
 return unresolved?3:0;
}catch(const exception&e){cerr<<e.what()<<endl;return 2;}
