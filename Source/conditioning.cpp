// Repeated full 74 degree strokes, without resetting position, contact, current
// or velocity between cycles. Archive the first run at the solver rate for SAT.
#define main single_landing_cli
#include "landing.cpp"
#undef main
int main(int argc,char**argv)try{
 if(argc!=4)throw runtime_error("conditioning Landing_envelopes.tsv raw.bin cycles.csv");
 auto ex=make_unique<Experiment>();auto&a=*ex;
 a.open(argv[1]);a.hz=4800;a.seconds=64.;a.reverse=32.;a.angle=74.*deg;
 a.targetV=12.;a.bscale=1.;a.load=.1;a.cut=0;
 a.h=1./a.hz;
 for(int k=0;k<a.n;k++)a.drag[k]=max(1e-7,min(a.diag[k]/.028,.0004));
 a.drag[0]+=a.load;a.drag[a.limit]=.025;a.drag[a.mot]=(.011/(26.*26.)+.000135)*a.bscale;
 int last=int(a.seconds*a.hz);
 ofstream raw(argv[2],ios::binary),out(argv[3]);
 if(!raw||!out)throw runtime_error("output path");
 out<<"cycle,out_s,home_s,start_G,start_P,top_T,top_G,top_P,home_T,home_G,home_P,dG,dP,arm_fall_during_out_deg,energy_residual_J,max_pitch_error\n"<<setprecision(15);
 auto save=[&](){raw.write(reinterpret_cast<char*>(&a.q[0]),a.n*sizeof(double));};
 save();
 for(int pass=1;pass<=4;pass++){
  a.arrival=a.back=a.firstG=-1;
  a.tpeak=a.gpeak=a.backtravel=a.drift=a.peakHold=0.;
  double g0=a.q[0]/deg,p0=a.q[4]/deg;
  for(int k=0;k<last;k++){a.step(k);if(pass==1)save();}
  double g1=a.q[0]/deg,p1=a.q[4]/deg;
  out<<pass<<','<<a.arrival<<','<<a.back<<','<<g0<<','<<p0<<','<<a.tAt/deg<<','<<a.gAt/deg<<','<<a.pAt/deg<<','<<a.q[8]/deg<<','<<g1<<','<<p1<<','<<g1-g0<<','<<p1-p0<<','<<a.backtravel/deg<<','<<a.err<<','<<a.intrusion<<endl;
  cout<<"CYCLE "<<pass<<" end "<<g1<<' '<<p1<<" delta "<<g1-g0<<' '<<p1-p0<<" energy residual "<<a.err<<endl;
  if(a.arrival<=0||a.back<=a.reverse||abs(a.q[8])>1.e-7||a.err>1.e-6||a.intrusion>1.e-6||a.backtravel>1.e-7)throw runtime_error("cycle failed");
 }
 if(!raw)throw runtime_error("raw write failed");
 return 0;
}catch(const exception&e){cerr<<e.what()<<endl;return 2;}
