#include <cstdint>
#include <utility>
#include <limits>
#include <tuple>
// Atlas: reduced landing-path experiment, SI units. Distinct from the
// earlier 79-coordinate mechanism. Share only the tested complementarity solver.
// No prescribed timing, ratio lock, bearing hold or numerical snap to a detent.
#include "Drive/Engine/Source/solver.hpp"
#include <sstream>
struct Face {
    int id;
    double minus,plus;
    Link w;
    double peak=0, impulse=0,first=-1,peakGap=-1e9,flip=-1;
    int count=0;
};
struct Experiment {
    int hz,n=0,m=0,cut=0;
    double angle,V,targetV,reverse,seconds,bscale,load;
    Vec q{},v{},drag{},rhs{},diag{};
    array<Vec,5> mat{};
    vector<string> names;
    vector<Face> pairs;
    Solver solver;
    static constexpr int g=0, pole=4, mot=5, limit=8;
    static constexpr double coil=.18,ohm=90.,kc=.023;
    double I=0,arrival=-1,back=-1,firstG=-1,tpeak=0,gpeak=0,backtravel=0,drift=0,peakI=0,w0=0,intrusion=0,err=0;
    double E=0,heat=0,dragJ=0,diss=0,impJ=0,negwork=0,peakstop=0,h=0;
    double gAt=-1,pAt=-1,tAt=-1,peakHold=0,arriveAngle=-1;
    // The complementarity solver uses an absolute impulse threshold. Express
    // its inertia block and RHS together in micro-units. The scaled system
    // has identical primal velocities, report physical impulses in N m s.
    static constexpr double scale=1.e6;
    int mode=0,trips=0;
    void open(const string& fn) {
        ifstream f(fn);
        f>>n>>m;
        if(!f||n!=27||m!=29)throw runtime_error("topology");
        for(int j=0;j<n;j++){
            string s;
            f>>s;names.push_back(s);
            for(int k=0;k<n;k++){
                double x;f>>x;
                if(k==j)diag[j]=x;
                if(j<5)mat[j][k]=x;
                else if(j!=k&&abs(x)>1.e-18)throw runtime_error("cross inertia");
            }
            if(!(diag[j]>0))throw runtime_error("inertia");
        }
        if(names[g]!="G"||names[mot]!="motor"||names[limit]!="T"||names[pole]!="P") throw runtime_error("shaft index");
        for(int j=0;j<m;j++){
            Face a; f>>a.id>>a.minus>>a.plus;
            for(int k=0;k<n;k++){
                double x;f>>x;if(x!=0)a.w.add(k,x);
            }
            if(!f||a.minus<1.e-8||a.plus<1.e-8||a.w.n<2)throw runtime_error("invalid tooth envelope");
            pairs.push_back(a);
        }
    }
    double quadratic(const Vec& w)const{
        double r=0;
        for(int j=0;j<5;j++)for(int k=0;k<5;k++)r+=w[j]*mat[j][k]*w[k];
        for(int j=5;j<n;j++)r+=w[j]*w[j]*diag[j];
        return .5*r;
    }
    double stock()const{return quadratic(v)+.5*coil*I*I;}
    // Implicit rotor damping and DC back EMF, coupled on the same step
    // as the tooth impulses. The zero-voltage mode shorts the idealized motor.
    void step(int frame) {
        const double time=frame*h;
        mode=(time>=1.5&&time<reverse&&arrival<0)?1:((time>=reverse&&back<0)?-1:0);
        V=mode*targetV;
        const double D=coil+h*ohm;
        const double Io=(coil*I+h*V)/D;
        Vec A=diag;
        for(int i=0;i<n;i++){
            if(i<5){rhs[i]=0.;for(int j=0;j<5;j++)rhs[i]+=mat[i][j]*v[j];}
            else rhs[i]=diag[i]*v[i];
            A[i]+=h*drag[i];
        }
        rhs[mot]+=h*kc*Io;
        A[mot]+=h*h*kc*kc/D;
        auto working=mat;
        for(int i=0;i<n;i++){
            A[i]*=scale;rhs[i]*=scale;
            if(i<5)for(int j=0;j<5;j++)working[i][j]*=scale;
        }
        solver.begin(A,working,rhs,n);
        // Conservative inner envelope: the smallest recorded B allowance,
        // independently on each flank. All inequalities in tooth radians.
        // No exact gear-ratio constraints are imposed here.
        for(int i=0;i<m;i++){
            const Face&b=pairs[i];if(cut==b.id)continue;
            const double phase=b.w.dot(q);
            solver.add(b.w,(-b.minus-phase)/h,2*i);
            solver.add(-b.w,(phase-b.plus)/h,2*i+1);
        }
        solver.add(Link(limit),-q[limit]/h,2*m);
        solver.add(-Link(limit),(q[limit]-angle)/h,2*m+1);
        solver.solve();
        double lost=0;
        for(int j=0;j<solver.nr;j++){
            const auto&r=solver.rows[j];if(r.lambda<=0.)continue;
            const double J=r.lambda/scale;
            const double z=-J*r.a.dot(solver.vel);
            lost+=z;
            if(z<0.)negwork-=z;
            if(r.key>=2*m){peakstop=max(peakstop,J/h);continue;}
            auto &b=pairs[r.key/2];
            if(b.first<0)b.first=time+h;
            if(b.flip<0&&time>=reverse)b.flip=time+h;
            b.count++;b.peak=max(b.peak,J/h);b.impulse+=J;
        }
        const double inew=Io-h*kc*solver.vel[mot]/D;
        const double dz=inew-I;
        Vec dv{};
        for(int k=0;k<n;k++)dv[k]=solver.vel[k]-v[k];
        diss+=.5*coil*dz*dz+quadratic(dv);
        v=solver.vel;
        I=inew;peakI=max(peakI,abs(I));w0=max(w0,abs(v[mot]));
        for(int k=0;k<n;k++){
            q[k]+=h*v[k];dragJ+=h*drag[k]*v[k]*v[k];
        }
        heat+=h*ohm*I*I;E+=h*V*I;impJ+=lost;
        for(auto& p:pairs)if(p.id!=cut){
            const double d=p.w.dot(q);
            p.peakGap=max(p.peakGap,max(-p.minus-d,d-p.plus));
            intrusion=max(intrusion,p.peakGap/tau);
        }
        err=max(err,abs(stock()+heat+dragJ+diss+impJ-E));
        if(!isfinite(E+q[g]+v[limit]+I))throw runtime_error("unbounded state");
        if(mode==1&&q[limit]>=angle-1e-10){
            arrival=time+h;trips++;arriveAngle=q[limit];
        }
        if(mode==-1&&tpeak>1.e-7&&q[limit]<=1e-10){back=time+h;trips++;}
        if(firstG<0&&abs(q[g])>1.e-6)firstG=time+h;
        if(time<reverse) {
            tpeak=max(tpeak,q[limit]);gpeak=max(gpeak,q[g]);
            backtravel=max(backtravel,tpeak-q[limit]);
            gAt=q[g];pAt=q[pole];tAt=q[limit];
            if(arrival>0)peakHold=max(peakHold,abs(q[limit]-arriveAngle));
        } else drift=max(drift,q[limit]-tAt);
    }
    void run(const string &out, int stride) {
        ofstream trace(out+".csv"),summary(out+"_summary.csv"),edges(out+"_pairs.csv");
        if(!trace||!summary||!edges)throw runtime_error("output");
        trace<<setprecision(14);
        trace<<"seconds,command_V,current_A,omega_motor_rad_s,omega_T_rad_s,omega_G_rad_s,T_deg,G_deg,P_deg,pole_minus_T_over_16_deg,battery_J,field_and_spin_J,thermal_J,drag_J,impact_J,integrator_J,balance_J";
        for(const auto&s:names)trace<<",rad_"<<s;
        trace<<'\n';
        auto sample=[&](int tick){
            trace<<tick*h<<','<<V<<','<<I<<','<<v[mot]<<','<<v[limit]<<','<<v[g]<<','<<q[limit]/deg<<','<<q[g]/deg<<','<<q[pole]/deg<<','<<(q[pole]-q[limit]/16)/deg<<','<<E<<','<<stock()<<','<<heat<<','<<dragJ<<','<<impJ<<','<<diss<<','<<E-stock()-heat-dragJ-impJ-diss;
            for(int j=0;j<n;j++)trace<<','<<q[j];
            trace<<'\n';
        };
        for(int k=0;k<n;k++)drag[k]=max(1e-7,min(diag[k]/.028,.0004));
        drag[0]+=load;drag[limit]=.025;
        drag[mot]=(.011/(26.*26.)+.000135)*bscale;
        h=1./hz;V=0.;
        sample(0);
        int steps=int(llround(seconds*hz));
        for(int j=1;j<=steps;j++){
            step(j-1);
            if(j%stride==0||j==steps)sample(j);
        }
        int loaded=0;edges<<setprecision(14);
        edges<<"id,first_out_s,first_after_reverse_s,steps_on,impulse_Nms_per_phase_rad,peak_Nm_per_phase_rad,max_signed_pitch_violation\n";
        for(auto& a:pairs){
            if(a.first>=0)loaded++;
            edges<<a.id<<','<<a.first<<','<<a.flip<<','<<a.count<<','<<a.impulse<<','<<a.peak<<','<<(a.id==cut?0.:a.peakGap/tau)<<'\n';
        }
        summary<<setprecision(14);
        summary<<"Hz,steps,cut,voltage_V,limit_deg,drag_mult,reverse_s,first_carrier_s,t_out_s,t_home_s,arm_at_reverse_deg,carrier_at_reverse_deg,pole_at_reverse_deg,arm_end_deg,carrier_end_deg,pole_end_deg,arm_back_during_out_deg,arm_drift_after_reverse_deg,hold_drift_deg,peak_A,peak_motor_rad_s,peak_stop_Nm,loaded,battery_J,stored_J,thermal_J,viscous_J,contact_J,integrator_J,energy_error_J,positive_contact_work_J,pitch_violation,solver_passes,solver_worst,load_Nms,rotor_Nms\n";
        summary<<hz<<','<<steps<<','<<cut<<','<<targetV<<','<<angle/deg<<','<<bscale<<','<<reverse<<','<<firstG<<','<<arrival<<','<<back<<','<<tAt/deg<<','<<gAt/deg<<','<<pAt/deg<<','<<q[limit]/deg<<','<<q[g]/deg<<','<<q[pole]/deg<<','<<backtravel/deg<<','<<drift/deg<<','<<peakHold/deg<<','<<peakI<<','<<w0<<','<<peakstop<<','<<loaded<<','<<E<<','<<stock()<<','<<heat<<','<<dragJ<<','<<impJ<<','<<diss<<','<<err<<','<<negwork<<','<<intrusion<<','<<solver.high<<','<<solver.worst<<','<<load<<','<<drag[mot]<<'\n';
        cout<<hz<<" Hz "<<steps<<" steps, out "<<arrival<<", return "<<back<<", T/G/P "<<tAt/deg<<"/"<<gAt/deg<<"/"<<pAt/deg<<", end "<<q[limit]/deg<<"/"<<q[g]/deg<<"/"<<q[pole]/deg<<", peak "<<peakI<<" A, energy error "<<err<<", positive work "<<negwork<<" J, intrusion "<<intrusion<<", loaded "<<loaded<<", passes "<<solver.high<<endl;
    }
};
int main(int argc,char**argv)try{
    if(argc!=11){cerr<<"landing topology prefix Hz seconds reverse_s max_deg voltage_V drag_mult load_Nms cut_id\n";return 1;}
    auto p=make_unique<Experiment>();auto&a=*p;
    a.open(argv[1]);a.hz=stoi(argv[3]);a.seconds=stod(argv[4]);a.reverse=stod(argv[5]);a.angle=stod(argv[6])*deg;
    a.targetV=stod(argv[7]);a.bscale=stod(argv[8]);a.load=stod(argv[9]);a.cut=stoi(argv[10]);
    if(a.hz<1200||a.hz>48000||a.hz%60||a.seconds<=0||a.seconds>300||a.reverse<=1.5||a.reverse>a.seconds||a.angle<=0.||a.angle>74.0001*deg||a.bscale<.01||a.targetV<0||a.targetV>24||a.load<0)throw runtime_error("input bounds");
    if(a.cut&&none_of(a.pairs.begin(),a.pairs.end(),[&](const Face& b){return b.id==a.cut;}))throw runtime_error("cut edge not present");
    a.run(argv[2],a.hz/60);
    return 0;
}catch(const exception&e){cerr<<e.what()<<endl;return 2;}
