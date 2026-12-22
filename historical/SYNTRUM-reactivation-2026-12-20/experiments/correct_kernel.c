// Frozen two-pathway evaluator. Only the world step consumes the command mapping.
// Compile without fast-math or floating-point contraction.
#include <math.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

static const int direction[4] = {-7, 1, 7, -1};

static void sense(const uint8_t obs[4], double voltage[12], double recurrent[12],
                  double pre[12]) {
    // One active receptor in each group. The other two receive shunting inhibition.
    for (int i=0;i<12;i++) {
        const int excited=(i%3==obs[i/3]);
        const double input=excited ? .72 : 0.;
        const double inhibition=excited ? 0. : .72;
        const double shunt=excited ? 1. : exp(-5.*.72);
        double v=voltage[i], r=recurrent[i], count=0.;
        for (int tick=0;tick<3;tick++) {
            r*=shunt;
            v=fmax(0.,.76*v+input+r-inhibition);
            const double fired=(v>=1.);
            v-=fired;
            count+=fired;
            r=fmin(1.35,.88*r+.37*fired);
        }
        pre[i]=count/3.;
        voltage[i]=v;
        recurrent[i]=r;
    }
}

static void infer(const double source[12], int action, double reward, const double now[12],
                  const double models[2][4][12][13], const double offset[2][4][13],
                  const double typical[2], double drive, double route[2]) {
    double logit[2];
    for (int k=0;k<2;k++) {
        double prediction[13]={0};
        for (int i=0;i<12;i++) {
            if (!source[i]) continue;
            for (int j=0;j<13;j++)
                prediction[j]+=source[i]*models[k][action][i][j];
        }
        double total=0.;
        for (int j=0;j<12;j++) {
            double residual=now[j]-(prediction[j]+offset[k][action][j]);
            total+=residual*residual;
        }
        double outcome=reward-(prediction[12]+offset[k][action][12]);
        double loss=total/12.+.35*fmin(2.,outcome*outcome);
        double evidence=loss+1.5*fmax(0.,loss-typical[k]);
        double prior=(1.-.12*drive)*route[k]+.06*drive;
        logit[k]=log(.96*prior+.02)-6.*evidence;
    }
    double top=fmax(logit[0],logit[1]);
    double x=exp(logit[0]-top), y=exp(logit[1]-top);
    route[0]=x/(x+y);
    route[1]=y/(x+y);
}

static int race(const double pre[12], const double route[2], const double bank[2][12][4],
                const double bias[4], const double clock[4], double potential[4]) {
    double fastest=INFINITY;
    int command=0;
    for (int m=0;m<4;m++) {
        double v=0.;
        for (int i=0;i<12;i++)
            v+=pre[i]*(route[0]*bank[0][i][m]+route[1]*bank[1][i][m]);
        potential[m]=v+bias[m];
        double latency=clock[m]*(1./exp(potential[m]));
        if (latency<fastest) {
            fastest=latency;
            command=m;
        }
    }
    return command;
}

int rollout(size_t n, const double bank[2][12][4], const double bias[4],
            const double models[2][4][12][13], const double offset[2][4][13],
            const double typical[2], const double initial[2], double drive,
            const uint8_t grids[5][49], const uint8_t starts[5],
            const uint8_t mapping[4], const double clocks[][4], const uint8_t ranks[],
            uint8_t record[][2], double (*diagnostic)[18]) {
    for (size_t rep=0;rep<n;rep++) {
        double route[2]={initial[0],initial[1]};
        for (int ep=0;ep<5;ep++) {
            int pending=0, pos=starts[ep];
            uint8_t grid[49];
            memcpy(grid,grids[ep],sizeof(grid));
            double voltage[12]={0}, recurrent[12]={0}, source[12]={0}, reward=0.;
            int command=0;
            for (int t=0;t<(ep==4?4:24);t++) {
                size_t ix=100*rep+24*ep+t;
                uint8_t obs[4];
                for (int m=0;m<4;m++) obs[m]=grid[pos+direction[m]];
                double pre[12], potential[4];
                sense(obs,voltage,recurrent,pre);
                if (t) infer(source,command,reward,pre,models,offset,typical,drive,route);
                command=race(pre,route,bank,bias,clocks[ix],potential);
                if (diagnostic) {
                    memcpy(diagnostic[ix],pre,sizeof(pre));
                    memcpy(diagnostic[ix]+12,route,sizeof(route));
                    memcpy(diagnostic[ix]+14,potential,sizeof(potential));
                }
                memcpy(source,pre,sizeof(pre));

                // Examiner-only dynamics. Choice has already occurred.
                int dst=pos+direction[mapping[command]], tile=grid[dst];
                record[ix][0]=obs[0]+3*obs[1]+9*obs[2]+27*obs[3];
                record[ix][1]=command+4*(tile==1)+8*pending;
                reward=pending-.03-.2*(tile==1);
                pending=(tile==2);
                if (tile!=1) pos=dst;
                if (pending) {
                    grid[pos]=0;
                    int rank=ranks[ix], cell=0;
                    for (;cell<49;cell++)
                        if (grid[cell]==0 && cell!=pos && rank--==0) break;
                    if (cell==49) return -1;
                    grid[cell]=2;
                }
            }
        }
    }
    return 0;
}
