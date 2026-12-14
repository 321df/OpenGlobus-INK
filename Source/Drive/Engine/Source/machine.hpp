#include "solver.hpp"
struct Machine:Rig {
 Solver solver;
 double brakeTorque=0,backImpulse=0,backflow=0,forward=0,brakeB=0,hubJ=0,maxHub=0,hubPeak=0,hubImpulse=0,hubDrive=0,leadMax=0;
 double Va=0,driverJ=0,rotorJ=0,peakA=0,peakVa=0;
 double time=0,h=0,volt[3]{},amps[3]{},first[2]{-1,-1},brake=0,stop=-1,home=-1;
 #include "dog.inc"
 int seats[2]{},mode=0;
 double drop=0,maxSpeed=0,firstDay=-1,firstPole=-1,firstG=-1;
 explicit Machine(const Config& cfg):Rig(cfg){h=1./c.hz; ifstream f("Source/profile.tsv");int m=0;
  f>>m>>edge;if(m!=1024)throw runtime_error("pawl profile");
  ramp.resize(m+1);for(double& d:ramp)f>>d;
  if(!f||ramp.back()<.00074)throw runtime_error("pawl profile");}
 static double slide(double a){return .01455*(1-cos(a))+.0055*sin(a);}
 double lon_at(double a)const{double x=cos(a),y=sin(a);return atan2(.382*x*y,x*x+.618*y*y);}
 void mesh_rows(const Vec* guess){
  int i=-1;
  for(auto& z:meshes){
   i++;if(!z.enabled)continue;
   bool cam=z.tag=="D10RB";
      Link left=cam?g*(-2*dlc):z.x;
   if(cam&&guess){double da=h*g.dot(*guess);if(abs(da)>1e-10)left=g*(-2*(lon_at(g.dot(q)+da)-lc)/da);}
   double xx=(cam?-2*lc:left.dot(q))*z.a/tau;
   double yy=z.y.dot(q)*z.b/tau,ph=xx+yy;
   if(abs(ph)>.36)throw runtime_error("lost tooth "+z.tag+" at "+to_string(time)+" residual "+to_string(ph));
   double u=(xx-floor(xx))*z.n;int j=int(u)%z.n,k=(j+1)%z.n;u-=floor(u);
   double lower=z.lo[j]+u*(z.lo[k]-z.lo[j]),upper=z.hi[j]+u*(z.hi[k]-z.hi[j]);
   z.margin=min(ph-lower,upper-ph);
   z.intrusion=max(z.intrusion,-z.margin);z.maxphase=max(z.maxphase,abs(ph));z.flank=0;
   double rate=abs(left.dot(solver.vel))*abs(z.a)/tau+abs(z.y.dot(solver.vel))*abs(z.b)/tau;
   double reach=max(.0045,1.6*h*rate);
   double dx=0,dy=0;
   if(guess){dx=h*z.a/tau*left.dot(*guess);dy=h*z.b/tau*z.y.dot(*guess);reach=max(reach,abs(dx+dy)+.002);}
   for(int b=0;b<2;b++){
    double gap=b?upper-ph:ph-lower;if(gap>reach)continue;
    auto& table=b?z.hi:z.lo;
    double slope=z.n*(table[k]-table[j]);
    if(guess&&abs(dx)>1e-10){
     double us=z.n*(xx+dx-floor(xx+dx));
     int is=int(us)%z.n;double fx=table[is]+(us-floor(us))*(table[(is+1)%z.n]-table[is]);
     slope=(fx-(b?upper:lower))/dx;
    }
    Link d=left*((1-slope)*z.a/tau)+z.y*(z.b/tau);
    solver.add(b?-d:d,-gap*(gap<0?.45:1.)/h,2*i+b);
   }
  }
 }
 void step(int tick){
  double localTime=(tick%c.hz)*h;time=tick*h;cams();
  bool on=localTime>=.05-1e-12&&localTime<.05+c.width-1e-12;
  mode=c.motor&&time>=c.engage&&time<c.reverse&&stop<0?1:c.motor&&time>=c.reverse&&home<0?-1:0;
  volt[0]=on?c.ve:0;volt[1]=on?c.vo:0;volt[2]=c.vm*mode;
  Vec inertia=J,f{},rhs{},diag{},vis=damp;
  double cm=mass.at("lat").J+mass.at("camA").m*.00268*.00268;
  double lm=mass.at("D10R").J*4+mass.at("camB").m*.00772*.00772;
  inertia[0]+=cm*dlat*dlat+lm*dlc*dlc;
  f[0]+=(cm*dlat*ddlat+lm*dlc*ddlc)*v[0]*v[0];
  double ctr=c.start+third.dot(q)/tau;
  for(int i=1;i<=3;i++){
   if(fmod(ctr,10.)<9)break;
   ctr=floor(ctr/10.)+fmod(ctr,10.)-9.;
   double m=mass.at("n"+to_string(i)).J+mass.at("b"+to_string(i)).J*100/81;
   inertia[third.id[0]]+=m*pow(third.val[0]/10,2);
  }
  // Electromagnetic forces from coenergy 1/2 * L(x) * i^2.
  for(int i=0;i<2;i++){
   int j=ee+i;
   double a=q[j],lever=.01455*sin(a)+.0055*cos(a),d2=.01455*cos(a)-.0055*sin(a);
   double m=mass.at(i?"slideO":"slideE").m;
   double Lx=.020/slide(tooth),L=1.6+Lx*slide(a);
   amps[i]=(L*amps[i]+h*volt[i])/(L+h*(240+Lx*lever*v[j]));
   inertia[j]+=m*lever*lever;
   f[j]=.5*amps[i]*amps[i]*Lx*lever-c.baseNm-c.ret*a/tooth-m*lever*d2*v[j]*v[j];
   for(int k=2*i;k<2*i+2;k++){
    int u=jaw+k;
    double stiffness=k%2?c.pushK:c.dogK;
    f[u]=-(k%2?c.pushN:c.hold)-stiffness*q[u];vis[u]+=stiffness*h;
    if(k%2){
     double radius=.01085+q[u],m0=J[u];
     inertia[j]+=m0*(radius*radius-.01085*.01085);
     f[j]-=2*m0*radius*v[j]*v[u];f[u]+=m0*radius*v[j]*v[j];
    }
   }
  }
  // Optional prewound torsion springs on carrier and polar outputs.
  // The reference winds are 4 radians in opposite directions.
  g.apply(f,-c.bias-abs(c.bias)*.25*g.dot(q));
  p.apply(f,.25*c.bias-abs(c.bias)*.0625*p.dot(q));
  // Signed bus command and finite series pass voltage. Back EMF is evaluated
  // exactly as in the direct-drive reference. Only the drive circuit changes.
  Va=volt[2];
  if(mode && c.limitA>0){
   const double need=(.18+90*h)*c.limitA/h + mode*(.023*v[mot]-.18*amps[2]/h);
   Va=mode*clamp(need,0.,c.vm);
  }
  amps[2]=(.18*amps[2]+h*(Va-.023*v[mot]))/(.18+90*h);
  driverJ+=h*(volt[2]-Va)*amps[2];
  peakA=max(peakA,abs(amps[2]));peakVa=max(peakVa,abs(Va));
  // Additional passive viscous torque on the rotor, referenced to the case.
  vis[mot]+=c.rotorB;
  if(hubO>=0){
   // Self-actuated overrunning drag. No pulse, clock, index or motor input.
   // The shoe is released on the driving flank; a leading output loads the case.
   double z=clamp((q[hubO]-q[o])/c.rise,0.,1.);
   brakeB=c.overrunB*z*z*(3.-2.*z);
   // The one-way dissipation term is implicit in contact 184.
  }
  f[mot]+=.023*amps[2];
  if(mode)vis[t]+=c.buffer*pow(max(0.,1-(mode>0?74*deg-q[t]:q[t])/.10),2);
  for(int i=0;i<n;i++){
   rhs[i]=inertia[i]*v[i]+h*f[i];diag[i]=inertia[i]+h*vis[i];
   if(i<5)for(int j=0;j<5;j++)rhs[i]+=hub[i][j]*v[j];
  }
  solver.begin(diag,hub,rhs,n);
  auto lock=[&](int j){solver.inv[j]=solver.vel[j]=0;};
  auto limit=[&](int j,double l,double b,int key){
   solver.add(Link(j),(l-q[j])/h,key);solver.add(-Link(j),(q[j]-b)/h,key+1);
  };
  if(hubO>=0){
   // Positive overrun loads a unidirectional viscous brake to the housing.
   // 0 <= impulse _|_ -w_pin + impulse/(h*B) >= 0. It releases on recoil.
   if(brakeB>1e-14)solver.add(-Link(hubO),0,184,1./(h*brakeB));
   // Opposite shoulder physically bounds free play even if the brake slips.
   solver.add(Link(hubO)-Link(o),(q[o]-q[hubO])/h,182);
   solver.add(Link(o)-Link(hubO),(q[hubO]-q[o]-.025)/h,183);
  }
  if(mode==0)lock(t);else limit(t,0,74*deg,180);
  for(int i=0;i<2;i++)limit(ee+i,0,c.stroke,158+i*2);
  for(int k=0;k<4;k++)limit(jaw+k,0,.00096,162+k*4);
  // Re-evaluate both flanks at the predicted endpoint, including remote impacts that
  // may accelerate a previously stationary shaft within the step. Iterate the secant.
  const int baseRows=solver.nr;Vec free=solver.vel,guess{};
  for(int attempt=0;attempt<14;attempt++){
   solver.vel=free;solver.nr=baseRows;for(int j=0;j<baseRows;j++)solver.rows[j].lambda=0;
   mesh_rows(attempt?&guess:nullptr);dogs(attempt?&guess:nullptr);solver.solve();guess=solver.vel;
   double worst=0;
   for(const auto& mesh:meshes)if(mesh.enabled){
    const bool cam=mesh.tag=="D10RB";
    double xx=(cam?-2*lon_at(g.dot(q)+h*g.dot(guess)):mesh.x.dot(q)+h*mesh.x.dot(guess))*mesh.a/tau;
    double yy=(mesh.y.dot(q)+h*mesh.y.dot(guess))*mesh.b/tau;
    double ph=xx+yy,u=mesh.n*(xx-floor(xx));int j=int(u)%mesh.n,k=(j+1)%mesh.n;
    double a=u-floor(u),low=mesh.lo[j]+a*(mesh.lo[k]-mesh.lo[j]),high=mesh.hi[j]+a*(mesh.hi[k]-mesh.hi[j]);
    worst=max(worst,max(low-ph,ph-high));
   }
   if(worst<2e-7 && dog_err(guess)<2.e-10)break;
  }
  for(int k=0;k<4;k++)normal[k]=stopForce[k]=0;
  drop=max(drop,dog_err(guess));hubDrive=brakeTorque=0;
  for(int j=0;j<solver.nr;j++){
   auto& row=solver.rows[j];
   if(row.key==184)brakeTorque=row.lambda/h;
   if(row.key==183)backImpulse+=row.lambda;
   if(row.key==182){hubDrive=row.lambda/h;hubImpulse+=row.lambda;}
   if(row.key>=162&&row.key<178&&row.lambda>1e-18){
    int d=row.key-162,k=d/4;
    if(d%4==2)normal[k]=row.lambda/h;
    if(d%4==3){stopForce[k]=row.lambda/(.00931*h);touch[k%2]++;}
   }
   if(row.key>=158||row.lambda<=1e-17)continue;
   auto& z=meshes[row.key/2];
   if(z.first<0)z.first=time+h;
   z.loaded++;double imp=abs(row.lambda*z.b/tau);
   z.impulse+=imp;z.peak=max(z.peak,imp/h);z.flank=(row.key%2?1.:-1.)*imp/h;
  }
  v=solver.vel;
  rotorJ+=h*c.rotorB*v[mot]*v[mot];
  for(int j=0;j<n;j++){
   if(!isfinite(v[j])||abs(v[j])>5000)throw runtime_error("speed out of range "+to_string(j));
   maxSpeed=max(maxSpeed,abs(v[j]));q[j]+=h*v[j];
  }
  if(hubO>=0){
   hubJ+=h*brakeTorque*v[hubO];
   // Positive power from the pinion to the wheel through the drive shoulder.
   const double toWheel=-hubDrive*v[o];
   backflow+=h*max(0.,toWheel);forward+=h*max(0.,-toWheel);
   maxHub=max(maxHub,q[hubO]-q[o]);hubPeak=max(hubPeak,abs(brakeTorque));
  }
  double dy=day.dot(v);brake+=h*(c.drag*v[0]*v[0]+c.daydrag*dy*dy);
  for(int i=0;i<2;i++){
   int w=e+i;
   double newphase=phaseAt(q[w]);
   int id=int(llround((q[w]+edge-newphase)/tooth));
   int k=2*i;
   if(q[jaw+k]<ramp.back()-.000002 && id!=seats[i]){
    if(id<seats[i])back[i]+=seats[i]-id;
    if(id>0&&first[i]<0)first[i]=time+h;
    seats[i]=id;
   }
   if(i==1&&localTime>=.30)leadMax=max(leadMax,abs(q[w]+edge-tooth*seats[i])/tooth);
   if((tick+1)%c.hz==0){
    int step=seats[i]-lastSeat[i],ask=(i?c.vo:c.ve)>0&&c.width>0;
    miss[i]+=max(0,ask-step);extra[i]+=max(0,step-ask);lastSeat[i]=seats[i];
   }
  }
  for(int k=0;k<4;k++)maxLift=max(maxLift,q[jaw+k]);
  if(mode==1&&q[t]>=74*deg-1e-11){stop=time+h;q[t]=74*deg;}
  if(mode==-1&&q[t]<1e-11){home=time+h;q[t]=0;}
  if(abs(day.dot(q))>1e-7&&firstDay<0)firstDay=time+h;
  if(abs(g.dot(q))>1e-7&&firstG<0)firstG=time+h;
  if(abs(p.dot(q))>1e-7&&firstPole<0)firstPole=time+h;
  time+=h;
 }
 using Output=vector<pair<string,double>>;
 Output read(){
  cams();Output x={{"s",time}};
  for(auto& [k,a]:axes)x.emplace_back(k,k=="D10R"?-2*lc:a.dot(q));
  for(int k=0;k<4;k++){
   string u=string(k%2?"push":"lock")+(k<2?"E":"O");
   x.emplace_back("rampN_"+u,normal[k]);x.emplace_back("faceN_"+u,stopForce[k]);
  }
  double phase=third.dot(q),n0=c.start+phase/tau;
  x.insert(x.end(),{{"phase",phase},{"outer",-shaft("D08C").dot(q)},{"count",n0},{"lat",lat},{"latCorrection",lat},{"lonCorrection",lc},
   {"slideE",-slide(q[ee])},{"slideO",-slide(q[oo])},{"camA",.00268*lat},{"camB",.00772*lc},
   {"stepE",double(seats[0])},{"stepO",double(seats[1])},{"VE",volt[0]},{"VO",volt[1]},{"VM",volt[2]},
   {"IE",amps[0]},{"IO",amps[1]},{"IM",amps[2]},{"wE",v[e]},{"wO",v[o]},{"wL",v[t]},
   {"wPin",hubO>=0?v[hubO]:v[o]},{"brakePin",-brakeTorque},{"drivePin",hubDrive},{"VA",Va},{"wMotor",v[mot]},{"lossDriver",driverJ},{"lossRotor",rotorJ},{"wRe",v[ee]},{"wRo",v[oo]},{"brakeLoss",brake},{"mode",double(mode)}});
  for(int i=1;i<=3;i++){
   n0=floor(n0/10)+max(0.,fmod(n0,10)-9.);
   x.emplace_back("n"+to_string(i),-tau*n0/10);x.emplace_back("b"+to_string(i),tau*n0/9);
  }
  for(auto& z:meshes)if(z.tag.size()==2||z.tag=="D03CO"||z.tag=="D06LA"||z.tag=="D05RB"){
   x.emplace_back("torque_"+z.tag,z.flank);x.emplace_back("slack_"+z.tag,z.margin);
  }
  return x;
 }
};
