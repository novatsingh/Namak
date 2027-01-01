/* Synchronous fork/join. Each worker accumulates locally and publishes once. */
typedef U (*N34Kernel)(D,D,U,U,U);
typedef struct {
    D data,key;
    U context,jobs;
    N34Kernel kernel;
    bool checked;
    U sums[MAX_JOBS];
} N34Job;
static U n34_slots[64];
static U *n34_slot(U i){
    if(i>=64)fail("atomic slot out of range");
    return n34_slots+i;
}
static U fn_atomic_add(U i,U delta){return __atomic_fetch_add(n34_slot(i),delta,__ATOMIC_SEQ_CST);}
static U fn_atomic_load(U i){return __atomic_load_n(n34_slot(i),__ATOMIC_SEQ_CST);}
static U fn_atomic_swap(U i,U value){return __atomic_exchange_n(n34_slot(i),value,__ATOMIC_SEQ_CST);}
static U fn_cpu_count(void){return workers(MAX_JOBS,1);}
static void n34_worker(void *ptr,U begin,U end,int lane){
    N34Job *j=ptr;
    U sum=0;
    for(U i=begin;i<end;i++){
        U v=j->kernel(j->data,j->key,j->context,i,j->jobs);
        sum=j->checked?namak_checked_add(sum,v):sum+v;
    }
    j->sums[lane]=sum;
}
static U n34_sum(D data,D key,U context,U jobs,U requested,N34Kernel fn,bool checked){
    if(!requested||requested>MAX_JOBS)fail("worker count must be 1..64");
    if(!jobs)return 0;
    N34Job j={data,key,context,jobs,fn,checked,{0}};
    int lanes=(int)least(least(requested,jobs),fn_cpu_count());
    schedule(n34_worker,&j,jobs,lanes);
    U sum=0;
    for(int i=0;i<lanes;i++)sum=checked?namak_checked_add(sum,j.sums[i]):sum+j.sums[i];
    return sum;
}
