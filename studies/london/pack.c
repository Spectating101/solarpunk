// stdin: LCLid,stdorToU,DateTime,KWH... -> OUT/use.bin (homes x 29184 int32 Wh, -1 = none) and OUT/homes.txt. Half-hours from 1 July 2012 to 28 February 2014.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define N 29184
static int days(int y,int m,int d){y-=m<=2;int e=y/400,o=y-e*400,p=(153*(m+(m>2?-3:9))+2)/5+d-1,q=o*365+o/4-o/100+p;return e*146097+q;}
static int*use[8000];static char id[8000][12],kind[8000][8];static int homes;static int slot[100000];
int main(int c,char**v){char*l=NULL;size_t cap=0;long rows=0,dup=0,diff=0,odd=0,nul=0,out=0,bad=0;int t0=days(2012,7,1);memset(slot,-1,sizeof slot);
 while(getline(&l,&cap,stdin)>0){if(strncmp(l,"MAC",3)){bad++;continue;}rows++;char*a=strchr(l,',');*a++=0;char*b=strchr(a,',');*b++=0;char*d=strchr(b,',');*d++=0;
  int n=atoi(l+3);if(n<0||n>=100000)abort();if(slot[n]<0){if(homes==8000)abort();slot[n]=homes;strncpy(id[homes],l,11);strncpy(kind[homes],a,7);use[homes]=malloc(N*4);for(int i=0;i<N;i++)use[homes][i]=-1;homes++;}
  int y,mo,da,h,mi,s;if(sscanf(b,"%d-%d-%d %d:%d:%d",&y,&mo,&da,&h,&mi,&s)!=6){bad++;continue;}if(s||mi%30){odd++;continue;}
  char*e;double k=strtod(d,&e);if(e==d){nul++;continue;}long i=(long)(days(y,mo,da)-t0)*48+h*2+mi/30;if(i<0||i>=N){out++;continue;}
  int w=(int)lround(k*1000),*p=&use[slot[n]][i];if(*p>=0){dup++;if(*p!=w)diff++;}*p=w;}
 char f[500];snprintf(f,500,"%s/use.bin",v[1]);FILE*o=fopen(f,"wb");for(int i=0;i<homes;i++)fwrite(use[i],4,N,o);fclose(o);snprintf(f,500,"%s/homes.txt",v[1]);o=fopen(f,"w");for(int i=0;i<homes;i++)fprintf(o,"%s %s\n",id[i],kind[i]);fclose(o);
 printf("rows %ld homes %d duplicates %ld (different value %ld) off-grid times %ld null %ld outside window %ld bad lines %ld\n",rows,homes,dup,diff,odd,nul,out,bad);}
