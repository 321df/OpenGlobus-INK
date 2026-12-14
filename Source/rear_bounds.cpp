// Continuous local distance bound for the three anti-return linkages.
// Geometry is taken from evaluated meshes at rest, millimetres, double precision.
// The other mechanisms are held at frame 1. This check is complementary to a
// simultaneous multi-mechanism pose sweep, not a tolerance study.
#define main seat_standalone
#include "seat.cpp"
#undef main
struct Law {double lift,ratchet,duty;D pin,unit,axial,axis;};
D unit(D a){return scale(a,1./sqrt(len2(a)));}
struct Follow:Body{
 vector<D> zero,linear,curve;double speed=0.,last=-9.;
 void read(ifstream&src,const Law&q){
  u n=read1<u>(src);group=read1<u>(src);u nv=read1<u>(src),nf=read1<u>(src);
  name.resize(n);src.read(name.data(),n);
  readv(src,zero,nv);
  if(group==2){readv(src,linear,nv);readv(src,curve,nv);}
  readv(src,triangles,nf);
  for(size_t j=0;j<nv;j++){
   D v=zero[j];box.include(v);
   if(group==2){
    for(double k:{4.,-4.})speed=max(speed,sqrt(len2(linear[j]+scale(curve[j],k))));
   }else if(group){
    bool rat=group==3;double rate=rat?abs(q.ratchet):abs(tan(q.lift));
    speed=max(speed,sqrt(len2(cross(v-(rat?q.axial:q.pin),rat?q.axis:q.unit)))*rate);
   }
  }
  if(speed>1.5)throw runtime_error("Increase export envelope");
  p=zero;init();last=0;
 }
 Bounds refresh(u i){
  Node& t=bvh[i];Bounds bb;
  if(t.left){
   auto x=refresh(t.left),y=refresh(t.right);
   bb=x;bb.include(y.l);bb.include(y.h);
  }else for(u k=t.offset;k<t.offset+t.n;k++)for(u j:triangles[k].i)bb.include(p[j]);
  return t.box=bb;
 }
 void pose(const Law&q,double h,double phi){
  if(!group)return;bool rat=group==3;double t=rat?phi:h;
  if(t==last)return;last=t;
  if(group==2){
   for(size_t j=0;j<p.size();j++)p[j]=zero[j]+scale(linear[j],t)+scale(curve[j],4*t*(1.-t));
  }else{
   double angle=rat?q.ratchet*t:asin(sin(q.lift)*t);
   D o=rat?q.axial:q.pin,up=rat?q.axis:q.unit;
   double c=cos(angle),s=sin(angle);
   for(size_t j=0;j<p.size();j++){
    D v=zero[j]-o;
    p[j]=o+scale(v,c)+scale(cross(up,v),s)+scale(up,dot(up,v)*(1.-c));
   }
  }
  refresh(0);
 }
};
struct Result {
 double low=1.e8,sample=1.e8,at=0;
 int count=0;
 bool run(Follow&x,Follow&y,const Law&q,bool fall){
  double speed=(x.group==3?x.speed*(fall?1.-q.duty:q.duty):x.speed)+(y.group==3?y.speed*(fall?1.-q.duty:q.duty):y.speed);
  double t=0.;
  // If the closest distance at t0 is > L*dt, no point of the two
  // piecewise-linear surfaces can first touch before t0 + dt. Use a
  // triangle SAT at t0=0, and only advance inside an already clear interval.
  for(;;){
   double h=fall?1.-t:t,phi=fall?q.duty+(1.-q.duty)*t:q.duty*t;
   x.pose(q,h,phi);y.pose(q,h,phi);count++;
   if(t==0.){
    Interval a;D z{};if(overlap(x,0,y,0,Sweep(z,z),a)){low=0;sample=0;at=phi;return false;}
   }
   Pair b;b.limit=16.;b.close(x,0,y,0);
   double gap=sqrt(b.limit);
   if(gap<sample){sample=gap;at=phi;}
   if(gap<=.00006||count>30000){low=0;return false;}
   if(t==1.){low=min(low,gap);return true;}
   double dt=min(1.-t,.72*(gap-.00005)/speed);
   low=min(low,gap-speed*dt);t=min(1.,t+dt);
  }
 }
};
int main(int argc,char**argv)try{
 if(argc!=3)throw runtime_error("rear_bounds rear.bin output_prefix");
 auto start=chrono::steady_clock::now();
 ifstream src(argv[1],ios::binary);
 if(read1<u>(src)!=0x52eab35d)throw runtime_error("header");
 auto nobj=read1<u>(src);string prefix=argv[2];
 ofstream f(prefix+".csv",ios::binary);
 f<<"\xEF\xBB\xBF" "station,part1,part2,probes,lower_bound_mm,smallest_sample_mm,phase_of_sample,unresolved\n"<<setprecision(11);
 int bodies=0,near=0,attempts=0,fail=0,tests=0;
 double bound=1e8,lowest=1e8,sp=0;
 for(int j=1;j<=3;j++){
  if(read1<u>(src)!=u(j))throw runtime_error("order");
  u n=read1<u>(src),m=read1<u>(src);bodies+=n;near+=m;
  Law q=read1<Law>(src);q.unit=unit(q.unit);q.axis=unit(q.axis);
  vector<Follow> arr(n+m);
  for(auto&o:arr){o.read(src,q);sp=max(sp,o.speed);}
  for(u i=0;i<n;i++)for(u k=i+1;k<n+m;k++){
   auto&x=arr[i];auto&y=arr[k];
   if(x.group==y.group||(x.group==3&&y.group==0))continue;
   // Skip pairs with a simple, strict rest-box lower bound > 1.15 mm.
   if(sqrt(boxdist(x.box,y.box))>1.15+x.speed+y.speed)continue;
   Result r;bool yes=r.run(x,y,q,false);
   if(yes&&(x.group==3||y.group==3))yes=r.run(x,y,q,true);
   if(!yes){fail++;cout<<"UNCERTAIN "<<j<<' '<<x.name<<" | "<<y.name<<' '<<r.sample<<" at "<<r.at<<endl;}
   bound=min(bound,r.low);lowest=min(lowest,r.sample);attempts++;tests+=r.count;
   f<<j<<",\""<<x.name<<"\",\""<<y.name<<"\","<<r.count<<','<<r.low<<','<<r.sample<<','<<r.at<<','<<!yes<<'\n';
  }
  cout<<"Station "<<j<<"  cumulative pairs "<<attempts<<", intervals+ends "<<tests<<", lower bound "<<bound<<", smallest sample "<<lowest<<endl;
 }
 ofstream r(prefix+".json");r<<setprecision(12)<<"{\"bodies\":"<<nobj<<",\"tested_bodies_with_wheels\":"<<bodies<<",\"station_neighbours_including_duplicates\":"<<near<<",\"pairs\":"<<attempts<<",\"probe_count\":"<<tests<<",\"max_path_speed_per_normalized_lift_or_pitch\":"<<sp<<",\"lower_bound_mm\":"<<bound<<",\"smallest_sample_mm\":"<<lowest<<",\"unresolved\":"<<fail<<",\"triangle_distances\":"<<work<<",\"time_s\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"scope\":\"One nominal pitch, rising and falling. Tests move the follower including spring interpolation and the matching ratchet. Each neighbouring mechanism is frozen in its frame 1 pose. Wheel alone against stationary parts and tolerance stack are outside this check.\"}\n";
 return fail?2:0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
