#include "machine.hpp"
#include "watch.hpp"
int main(int argc,char** argv)try{
 Config c;
 if(argc<2){cerr<<"Coupled.exe prefix [seconds Hz sampleHz earthV orbitV width load daydrag motor cut samples start pawl_N buffer motorV reverse_s engage_s bias_Nm dogK_Nm return_Nm excess_rad push_N base_Nm push_K current_limit_A rotor_drag_Nms overrun_Nms rise_rad]\n";return 2;}
 string tag=argv[1];
 if(argc>2)c.seconds=stoi(argv[2]);if(argc>3)c.hz=stoi(argv[3]);if(argc>4)c.fps=stoi(argv[4]);
 if(argc>5)c.ve=stod(argv[5]);if(argc>6)c.vo=stod(argv[6]);if(argc>7)c.width=stod(argv[7]);
 if(argc>8)c.drag=stod(argv[8]);if(argc>9)c.daydrag=stod(argv[9]);if(argc>10)c.motor=stoi(argv[10]);
 if(argc>11)c.cut=argv[11];if(argc>12)c.res=stoi(argv[12]);if(argc>13)c.start=stoi(argv[13]);
 if(argc>14)c.hold=stod(argv[14]);if(argc>15)c.buffer=stod(argv[15]);
 if(argc>25)c.pushK=stod(argv[25]);if(!isfinite(c.pushK)||c.pushK<0||c.pushK>500)return 2;
 if(argc>23)c.pushN=stod(argv[23]);if(argc>24)c.baseNm=stod(argv[24]);
 if(!isfinite(c.pushN+c.baseNm)||c.pushN<0||c.baseNm<0||c.pushN>.1||c.baseNm>.01)return 2;
 if(argc>19)c.bias=stod(argv[19]);if(argc>20)c.dogK=stod(argv[20]);if(argc>21)c.ret=stod(argv[21]);if(argc>22)c.stroke=tooth+stod(argv[22]);
 if(!isfinite(c.bias+c.dogK+c.ret+c.stroke)||abs(c.bias)>.01||c.dogK<0||c.dogK>500||c.ret<0||c.ret>.002||c.stroke<.09||c.stroke>.115)return 2;
 if(argc>16)c.vm=stod(argv[16]);if(argc>17)c.reverse=stod(argv[17]);if(argc>18)c.engage=stod(argv[18]);if(!isfinite(c.engage)||c.engage<0||c.reverse<=c.engage||c.vm<0||c.vm>24||c.reverse<1.5||!isfinite(c.vm+c.reverse))return 2; if(c.seconds<1||c.seconds>86400||c.hz<2400||c.hz>19200||c.fps<1||c.hz%c.fps||c.hz%20||
 c.ve<0||c.ve>32||c.vo<0||c.vo>32||c.width<0||c.width>.6||c.drag<0||c.daydrag<0||
 c.hold<0||c.buffer<0||!isfinite(c.ve+c.vo+c.width+c.drag+c.daydrag+c.hold+c.buffer))
 throw runtime_error("invalid parameters");
 if(argc>26)c.limitA=stod(argv[26]);
 if(argc>27)c.rotorB=stod(argv[27]);
 if(!isfinite(c.limitA+c.rotorB)||c.limitA<0||c.limitA>1||c.rotorB<0||c.rotorB>.01)throw runtime_error("invalid drive");
 if(argc>28)c.overrunB=stod(argv[28]);
 if(argc>29)c.rise=stod(argv[29]);
 if(!isfinite(c.overrunB+c.rise)||c.overrunB<0||c.overrunB>20||c.rise<.00001||c.rise>.05)throw runtime_error("invalid shoe");
 auto begin=chrono::steady_clock::now();
 auto holder=make_unique<Machine>(c);auto& sim=*holder;
 ofstream csv(tag+".csv"),out(tag+"_summary.csv"),hits(tag+"_contacts.csv");
 if(!csv||!out||!hits)throw runtime_error("output path error");
 csv<<setprecision(14);out<<setprecision(14);hits<<setprecision(14);
 auto emit=[&](bool first){
  auto row=sim.read();
  if(first){for(auto& [k,a]:row)csv<<k<<(k==row.back().first?'\n':',');}
  for(auto& [k,a]:row)csv<<a<<(k==row.back().first?'\n':',');
 };
 ofstream check(tag+"_events.csv");
 if(!check)throw runtime_error("output path - event file");
 Watch watch;check<<setprecision(16);watch.header(check);
 emit(true);
 for(int i=0;i<c.hz*c.seconds;i++){sim.step(i);watch.record(i,sim,check);if((i+1)%(c.hz/c.fps)==0)emit(false);}
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-begin).count();
 hits<<"pair,enabled,z1,z2_signed,first_force_s,positive_steps,absolute_output_impulse_Nms,peak_output_Nm,max_phase_pitch,max_violation_pitch\n";
 double ph=0,err=0;int active=0;
 for(auto& z:sim.meshes){
  ph=max(ph,z.maxphase);err=max(err,z.intrusion);active+=z.loaded>0;
  hits<<z.tag<<','<<z.enabled<<','<<z.a<<','<<z.b<<','<<z.first<<','<<z.loaded<<','<<z.impulse<<','<<z.peak<<','<<z.maxphase<<','<<z.intrusion<<'\n';
 }
 out<<"seconds,hz,fs,ve,vo,pulse_s,load,daydrag,cut,minutes,initial,motor,Earth_steps,Orbit_steps,first_E,first_O,out_s,home_s,max_speed,penetration_m,brake_J,preload_N,stop_Nms,wall_s,table_size,dof,active,firstDay,firstG,firstPole,maxPitch,violationPitch,passes,violationRate,motorV,reverse_s,engage_s,bias_Nm,dog_N_m,return_Nm,stroke_rad,lock_contacts,push_contacts,miss_E,miss_O,extra_E,extra_O,back_E,back_O,maxLift_m,push_N,base_Nm,push_K,current_limit_A,rotor_drag_Nms,peakMotor_A,peakArmature_V,pass_loss_J,rotor_loss_J,overrun_Nms,rise_rad,hub_loss_J,hub_peak_Nm,max_gap_rad,hub_impulse_Nms,dwell_err_tooth,reverse_shoulder_Nms,reverse_face_J,forward_face_J\n"
 <<c.seconds<<','<<c.hz<<','<<c.fps<<','<<c.ve<<','<<c.vo<<','<<c.width<<','<<c.drag<<','<<c.daydrag<<','<<c.cut<<','<<c.period<<','<<c.start<<','<<c.motor<<','
 <<sim.seats[0]<<','<<sim.seats[1]<<','<<sim.first[0]<<','<<sim.first[1]<<','<<sim.stop<<','<<sim.home<<','<<sim.maxSpeed<<','<<sim.drop<<','<<sim.brake<<','<<c.hold<<','<<c.buffer<<','<<elapsed<<','<<c.res<<','<<sim.n<<','<<active<<','<<sim.firstDay<<','<<sim.firstG<<','<<sim.firstPole<<','<<ph<<','<<err<<','<<sim.solver.high<<','<<sim.solver.worst<<','<<c.vm<<','<<c.reverse<<','<<c.engage<<','<<c.bias<<','<<c.dogK<<','<<c.ret<<','<<c.stroke<<','<<sim.touch[0]<<','<<sim.touch[1]<<','<<sim.miss[0]<<','<<sim.miss[1]<<','<<sim.extra[0]<<','<<sim.extra[1]<<','<<sim.back[0]<<','<<sim.back[1]<<','<<sim.maxLift<<','<<c.pushN<<','<<c.baseNm<<','<<c.pushK<<','<<c.limitA<<','<<c.rotorB<<','<<sim.peakA<<','<<sim.peakVa<<','<<sim.driverJ<<','<<sim.rotorJ<<','<<c.overrunB<<','<<c.rise<<','<<sim.hubJ<<','<<sim.hubPeak<<','<<sim.maxHub<<','<<sim.hubImpulse<<','<<sim.leadMax<<','<<sim.backImpulse<<','<<sim.backflow<<','<<sim.forward<<'\n';
 cout<<tag<<" DOF "<<sim.n<<" seats "<<sim.seats[0]<<","<<sim.seats[1]<<" limit "<<sim.stop<<","<<sim.home<<" G "<<sim.g.dot(sim.q)<<" Y "<<sim.shaft("Y").dot(sim.q)<<" P "<<sim.p.dot(sim.q)<<" active "<<active<<" gap "<<err<<" vel "<<sim.maxSpeed<<" iter "<<sim.solver.high<<" err "<<sim.drop<<" extra "<<sim.extra[1]<<" miss "<<sim.miss[1]<<" back "<<sim.back[1]<<" wall "<<elapsed<<endl;
 return err>.0001 || sim.drop>2e-7?3:0;
}catch(const exception& ex){cerr<<ex.what()<<endl;return 1;}
