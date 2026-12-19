/* 12 independent scalar mul+add chains in registers: demand ~3 FP ops/cycle > 2 FP ports,
   so the loop is port-bound and two hyper-threads on one core must share the ports. */
#include <stdio.h>
#include <time.h>
#define STEP(x) x = x*b + c;
int main(void){
  double x0=1,x1=1.1,x2=1.2,x3=1.3,x4=1.4,x5=1.5,x6=1.6,x7=1.7,x8=1.8,x9=1.9,x10=2,x11=2.1;
  volatile double vb=0.9999999, vc=1e-7; double b=vb, c=vc;
  struct timespec t0,t1; clock_gettime(CLOCK_MONOTONIC,&t0);
  for(long n=0;n<300000000L;n++){
    STEP(x0)STEP(x1)STEP(x2)STEP(x3)STEP(x4)STEP(x5)STEP(x6)STEP(x7)STEP(x8)STEP(x9)STEP(x10)STEP(x11)
  }
  clock_gettime(CLOCK_MONOTONIC,&t1);
  printf("%.3f s (chk %.6f)\n",(t1.tv_sec-t0.tv_sec)+(t1.tv_nsec-t0.tv_nsec)/1e9,
         x0+x1+x2+x3+x4+x5+x6+x7+x8+x9+x10+x11);
  return 0;
}
