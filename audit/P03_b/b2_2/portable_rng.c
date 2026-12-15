#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
static void philox(uint32_t c[4],uint32_t k[2]){
 for(int r=0;r<10;r++){
 uint64_t a=(uint64_t)c[0]*UINT32_C(0xd2511f53),b=(uint64_t)c[2]*UINT32_C(0xcd9e8d57);
 uint32_t x=(uint32_t)(b>>32)^c[1]^k[0],y=(uint32_t)(a>>32)^c[3]^k[1];
 c[0]=x;c[1]=(uint32_t)b;c[2]=y;c[3]=(uint32_t)a;k[0]+=UINT32_C(0x9e3779b9);k[1]+=UINT32_C(0xbb67ae85);
 }}
static void threefry(uint32_t c[2],uint32_t k[2]){
 const unsigned R[]={13,15,26,6,17,29,16,24};uint32_t ks[]={k[0],k[1],UINT32_C(0x1bd11bda)^k[0]^k[1]};
 uint32_t x=c[0]+ks[0],y=c[1]+ks[1];for(unsigned r=0;r<20;r++){x+=y;unsigned n=R[r%8];y=((y<<n)|(y>>(32-n)))^x;if((r+1)%4==0){unsigned j=(r+1)/4;x+=ks[j%3];y+=ks[(j+1)%3]+j;}}
 c[0]=x;c[1]=y;}
int main(void){uint32_t a[4],k[2];while(scanf("%" SCNx32 " %" SCNx32 " %" SCNx32 " %" SCNx32 " %" SCNx32 " %" SCNx32,&a[0],&a[1],&a[2],&a[3],&k[0],&k[1])==6){uint32_t t[]={a[0],a[1]},tk[]={k[0],k[1]};philox(a,k);threefry(t,tk);printf("%08" PRIx32 " %08" PRIx32 " %08" PRIx32 " %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n",a[0],a[1],a[2],a[3],t[0],t[1]);}return 0;}
