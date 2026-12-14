// Loaded once from four contact envelopes, dimensions in SI. The boundary is periodic
// and discontinuous where the tip clears the radial flank. No angular indexing lock.
 double edge=0,maxLift=0,normal[4]{},stopForce[4]{};
 int lastSeat[2]{},miss[2]{},extra[2]{},back[2]{},touch[2]{};
 vector<double> ramp;
 double height(double beta) const{
  if(beta<=0)return 0;
  if(beta>=tooth)return ramp.back();
  double u=beta*(ramp.size()-1)/tooth;
  size_t j=min(size_t(u),ramp.size()-2);
  return ramp[j]+(u-j)*(ramp[j+1]-ramp[j]);
 }
 // Preserve the signed contact residual at the tooth boundary. The free
 // flank must use the very same tolerance as the seating and error tests.
 static constexpr double phaseTol=1.e-9;
 double phaseAt(double a)const{double u=(a+edge)-tooth*floor((a+edge)/tooth);return u>tooth-phaseTol?u-tooth:u;}
 Link rel(int k)const{return k%2?Link(e+k/2)-Link(ee+k/2):Link(e+k/2);}
 void dogs(const Vec* guess){
  for(int k=0;k<4;k++){
   int idx=jaw+k,key=162+4*k;
   auto theta=rel(k);double a=theta.dot(q),u=phaseAt(a),x=q[idx];
   // A tip falling into the valley can engage the steep face as soon as
   // it is below the addendum. The reaction goes back into the rocker or case.
   if(x<ramp.back()-2e-8&&u<tooth*.5)solver.add(theta,-u/h,key+3);
   double dx=guess?theta.dot(*guess)*h:0;
   double y=height(u);
   if(y==0&&u+dx<tooth*.15&&u+dx>=0)continue;
   double s=abs(dx)>1e-12?(height(u+dx)-y)/dx:(height(u+1e-6)-height(u-1e-6))/2e-6;
   // Keep the tip outside the tooth until the very last instant of the old flank.
   if(u+dx< -phaseTol&&x>=ramp.back()-2e-8){s=0;y=ramp.back();}
   if(y+s*dx>0 || s!=0)solver.add(Link(idx)-theta*s,(y-x)/h,key+2);
  }
 }
 double dog_err(const Vec& v1){
  double issue=0;
  for(int k=0;k<4;k++){
   auto theta=rel(k);
   double a=theta.dot(q),z=theta.dot(v1)*h;
   double x=q[jaw+k]+h*v1[jaw+k];
   double u=phaseAt(a);
   double need=height(phaseAt(a+z));
   if(u+z<0&&u+z>=-phaseTol&&q[jaw+k]<ramp.back()-2e-8)need=0;
   issue=max(issue,need-x);
  }
  return issue;
 }
