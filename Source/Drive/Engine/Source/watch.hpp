#pragma once
// Read-only witness. Counts all steps, independent of the trace downsampling.
// Nothing here is visible to the mechanics or the motor control.
struct Watch {
 int before[2]{},up[2]{},down[2]{},outOfTime[2]{},ticks=0;
 double first[2]{-1,-1},last[2]{-1,-1},dwell[2]{},error[2]{};
 double over=0,back=0,gap=0,shoeLoss=0,shaftLoss=0,directErr=0,coilOff=0,anti=0;
 double minBrakingW=0,minLanding=0,maxLanding=0, maxO=-1e9,minO=1e9;
 void header(ostream& out){
  out<<"second,steps_E,steps_O,events_E,events_O,reverse_E,reverse_O,late_E,late_O,first_E_s,first_O_s,last_E_s,last_O_s,max_hold_E_rad,max_hold_O_rad,final_err_E_rad,final_err_O_rad";
  out<<",drive_gap_rad,fwd_overshoot_O_rad,back_excursion_O_rad,brake_J,additional_rotor_J,min_brake_power_W,armature_error_V,armature_off_V,return_shoulder_Nms,min_landing_rad,max_landing_rad,min_O_rad,max_O_rad,checks\n";
 }
 void record(int tick,const Machine& m,ostream& out){
  const auto& c=m.c;int iSec=tick/c.hz,sub=tick%c.hz;
  double dt=double(sub+1)/c.hz;
  if(!sub){minLanding=maxLanding=m.q[m.t];}
  ticks++;
  for(int i=0;i<2;i++){
   const bool pulse=(i?c.vo:c.ve)>0&&c.width>0;
   int id=m.seats[i],diff=id-before[i];
   if(diff){
    up[i]+=max(0,diff);down[i]+=max(0,-diff);
    if(first[i]<0)first[i]=dt;
    last[i]=dt;
    if(!pulse||dt<.05-1e-12||dt>.25+1e-12)outOfTime[i]+=abs(diff);
   }
   before[i]=id;
   int target=pulse?(iSec+(dt>=.30)):0;
   double err=m.q[m.e+i]+m.edge-tooth*target;
   if(!pulse||dt<=.05||dt>=.30)dwell[i]=max(dwell[i],abs(err));
   error[i]=err;
  }
  auto q=m.q[m.o];
  minO=min(minO,q);maxO=max(maxO,q);
  int a=c.vo>0&&c.width>0?iSec:0;
  over=max(over,q+m.edge-tooth*(a+(c.vo>0&&c.width>0&&dt>.05)));
  back=max(back,tooth*a-q-m.edge);
  if(m.hubO>=0){
   gap=max(gap,m.q[m.hubO]-q);
   double w=m.brakeTorque*m.v[m.hubO];
   shoeLoss+=m.h*w;minBrakingW=min(minBrakingW,w);
   anti=m.backImpulse;
  }
  if(m.mode)directErr=max(directErr,abs(m.Va-m.mode*c.vm));
  else coilOff=max(coilOff,abs(m.Va));
  shaftLoss+=m.h*c.rotorB*m.v[m.mot]*m.v[m.mot];
  minLanding=min(minLanding,m.q[m.t]);maxLanding=max(maxLanding,m.q[m.t]);
  if(sub+1==c.hz){
   out<<iSec+1<<','<<before[0]<<','<<before[1];
   for(auto a1:{up,down,outOfTime})out<<','<<a1[0]<<','<<a1[1];
   for(auto a1:{first,last,dwell,error})out<<','<<a1[0]<<','<<a1[1];
   for(double val:{gap,over,back,shoeLoss,shaftLoss,minBrakingW,directErr,coilOff,anti,minLanding,maxLanding,minO,maxO})out<<','<<val;
   out<<','<<ticks<<'\n';
   int E=before[0],O=before[1];
   *this=Watch{};before[0]=E;before[1]=O;
  }
 }
};
