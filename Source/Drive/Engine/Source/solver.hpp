#include "rig.hpp"
// Frictionless impact, semi-implicit Euler. Cholesky on the active normal impulses.
// Negative impulses release the contact. Angular damping is accounted for separately.
struct Row {Link a,b;double target,lambda;int key;double reg;};
struct Solver {
 static constexpr int MAX=194;
 Row rows[MAX];bool old[MAX]{},used[MAX]{};int active[MAX],nr=0;
 double factor[MAX][MAX],x[MAX];int high=0;double worst=0;
 Vec inv{},vel{};double block[5][5]{};
 void begin(const Vec& diag,const array<Vec,5>& m,const Vec& rhs,int n){
  nr=0;
  for(int i=5;i<n;i++){inv[i]=1./diag[i];vel[i]=inv[i]*rhs[i];}
  double a[5][10]{};
  for(int i=0;i<5;i++){
   for(int j=0;j<5;j++)a[i][j]=i==j?diag[i]:m[i][j];a[i][5+i]=1;
  }
  for(int i=0;i<5;i++){
   double d=a[i][i];if(!(d>0))throw runtime_error("globe inertia");
   for(int j=i;j<10;j++)a[i][j]/=d;
   for(int r=0;r<5;r++)if(r!=i){double f=a[r][i];for(int j=i;j<10;j++)a[r][j]-=f*a[i][j];}
  }
  for(int i=0;i<5;i++){vel[i]=0;for(int j=0;j<5;j++){block[i][j]=a[i][j+5];vel[i]+=block[i][j]*rhs[j];}}
 }
 void add(Link a,double target,int key,double reg=0){
  Link b;
  for(int i=0;i<a.n;i++){
   int k=a.id[i];if(k>=5)b.add(k,a.val[i]*inv[k]);
   else for(int j=0;j<5;j++)b.add(j,block[k][j]*a.val[i]);
  }
  if(a.dot(b)<=1e-22)return;
  if(nr>=MAX)throw runtime_error("row overflow");
  rows[nr++]={a,b,target,0,key,reg};
 }
 void solve(){
  int count=0;
  for(int i=0;i<nr;i++){
   used[i]=old[rows[i].key]||rows[i].a.dot(vel)<rows[i].target-1e-10;
   if(used[i])active[count++]=i;
  }
  fill(old,old+MAX,false);Vec freeVel=vel;
  for(int pass=0;pass<160;pass++){
   high=max(high,pass);
   for(int i=0;i<count;i++){
    Row& u=rows[active[i]];
    double b=u.target-u.a.dot(freeVel);
    for(int j=0;j<i;j++){
     double w=u.a.dot(rows[active[j]].b);
     for(int l=0;l<j;l++)w-=factor[i][l]*factor[j][l];
     w/=factor[j][j];factor[i][j]=w;b-=w*x[j];
    }
    double d=u.a.dot(u.b)*(1.+1e-10)+u.reg;
    for(int j=0;j<i;j++)d-=factor[i][j]*factor[i][j];
    if(!(d>0))throw runtime_error("singular contact matrix");
    factor[i][i]=sqrt(d);x[i]=b/factor[i][i];
   }
   int remove=-1;double minv=-1e-18;
   for(int i=count-1;i>=0;i--){
    for(int j=i+1;j<count;j++)x[i]-=factor[j][i]*x[j];
    x[i]/=factor[i][i];if(x[i]<minv){minv=x[i];remove=i;}
   }
   if(remove>=0){used[active[remove]]=false;active[remove]=active[--count];continue;}
   vel=freeVel;
   for(int i=0;i<count;i++)rows[active[i]].b.apply(vel,max(0.,x[i]));
   int pick=-1;double gap=-1e-8;
   for(int i=0;i<nr;i++)if(!used[i]){
    double delta=rows[i].a.dot(vel)-rows[i].target;
    if(delta<gap)pick=i,gap=delta;
   }
   if(pick>=0){used[pick]=true;active[count++]=pick;continue;}
   for(int i=0;i<count;i++){
    auto& u=rows[active[i]];u.lambda=max(0.,x[i]);old[u.key]=true;
    worst=max(worst,u.target-u.a.dot(vel)-u.reg*u.lambda);
   }
   return;
  }
  throw runtime_error("active set failed");
 }
};
