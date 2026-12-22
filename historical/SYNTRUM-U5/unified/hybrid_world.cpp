#include "../experiments/diversity.cpp"
extern "C" World* start_h(const uint8_t*row,int q){return new World(row,q);}
extern "C" void end_h(World*w){delete w;}
extern "C" void observe_h(World*w,int t,int*o){w->observe(t,o);}
extern "C" double move_h(World*w,int t,int a){return w->step(t,a);}
