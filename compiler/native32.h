/* Checked, generation-tagged file and directory handles. Buffers belong to the caller. */
#include <errno.h>
#ifdef _WIN32
#include <shellapi.h>
#include <io.h>
#include <fcntl.h>
#include <sys/stat.h>
static wchar_t *n32_wide(const char *s){
    int n=MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,s,-1,NULL,0);
    wchar_t *w=n?malloc(sizeof(*w)*n):NULL;
    if(!w || !MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,s,-1,w,n))fail("invalid UTF-8 path");
    return w;
}
static char *n32_utf8(const wchar_t *w){
    int n=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w,-1,NULL,0,NULL,NULL);
    char *s=n?malloc(n):NULL;
    if(!s || !WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w,-1,s,n,NULL,NULL))fail("invalid path");
    return s;
}
#else
#include <dirent.h>
#endif
static void n32_init(void){
#ifdef _WIN32
    int n=0;
    wchar_t **args=CommandLineToArgvW(GetCommandLineW(),&n);
    if(!args || n<1)fail("cannot read arguments");
    av=calloc(n,sizeof(char*));
    if(!av)fail("out of memory");
    ac=n-1;
    for(int i=0;i<ac;i++)av[i]=n32_utf8(args[i+1]);
    LocalFree(args);
    if(_setmode(_fileno(stdout),_O_BINARY)==-1)fail("cannot set binary stdout");
#endif
}
static U fn_cli_count(void){return ac;}
static D fn_cli_arg(U i){const char *s=arg(i);return (D){(const unsigned char*)s,strlen(s)};}
static U fn_abort_with(U code,D msg){
    if(!code||code>255)fail("bad exit code");
    if(msg.n)fwrite(msg.p,1,msg.n,stderr);
    fputc('\n',stderr);
    exit((int)code);
}
static D fn_buf_view(ByteBuf b,U off,U n){
    if(off>b.n||n>b.n-off)fail("invalid byte span");
    return (D){n?b.p+off:(const unsigned char*)"",n};
}
static U fn_buf_move(ByteBuf b,U dst,U src,U n){
    D part=fn_buf_view(b,src,n);
    if(dst>b.n||n>b.n-dst)fail("invalid destination");
    if(n)memmove(b.p+dst,part.p,n);
    return n;
}
static U fn_find_byte(D d,U start,U ch){
    if(start>d.n||ch>255)fail("invalid byte search");
    if(start==d.n)return d.n;
    const unsigned char *p=memchr(d.p+start,(int)ch,d.n-start);
    return p?(U)(p-d.p):d.n;
}
typedef struct N32Dir {
    struct N32Dir *parent;
    char *path;
    int depth;
#ifdef _WIN32
    HANDLE dir;
    WIN32_FIND_DATAW data;
    bool first;
#else
    DIR *dir;
#endif
} N32Dir;
typedef struct { U id; FILE *file; N32Dir *dir; bool walker,writing; } N32Handle;
static N32Handle n32_handles[64];
static U n32_generation;
static N32Handle *n32_new(bool walker){
    for(U i=0;i<64;i++)if(!n32_handles[i].id){
        if(n32_generation==UINT64_MAX/64)fail("too many opens");
        n32_handles[i]=(N32Handle){.id=64*(++n32_generation)+i,.walker=walker};
        return n32_handles+i;
    }
    fail("handle limit");return NULL;
}
static N32Handle *n32_get(U id,bool walker){
    N32Handle *h=n32_handles+id%64;
    if(!id||h->id!=id||h->walker!=walker)fail("invalid handle");
    return h;
}
static char *n32_path(D d){
    if(!d.n||d.n>1048576||memchr(d.p,0,d.n))fail("invalid path");
    char *p=malloc(d.n+1);
    if(!p)fail("out of memory");
    memcpy(p,d.p,d.n);p[d.n]=0;return p;
}
static U n32_file(D d,bool writing){
    N32Handle *h=n32_new(false);
    h->writing=writing;
    char *path=n32_path(d);
#ifdef _WIN32
    wchar_t *w=n32_wide(path);
    if(writing){
        int fd=_wopen(w,_O_CREAT|_O_EXCL|_O_WRONLY|_O_BINARY,_S_IREAD|_S_IWRITE);
        if(fd>=0)h->file=_fdopen(fd,"wb");
    }else h->file=_wfopen(w,L"rb");
    free(w);
#else
    h->file=fopen(path,writing?"wbx":"rb");
#endif
    free(path);
    if(!h->file)fail(writing?"cannot create new file":"cannot open file");
    return h->id;
}
static U fn_file_open(D d){return n32_file(d,false);}
static U fn_file_create(D d){return n32_file(d,true);}
static U fn_file_size(U id){
    FILE *f=n32_get(id,false)->file;
#ifdef _WIN32
    __int64 size=_filelengthi64(_fileno(f));
    if(size<0)fail("file size failed");
    return (U)size;
#else
    struct stat st;
    if(fstat(fileno(f),&st)||!S_ISREG(st.st_mode)||st.st_size<0)fail("invalid input file");
    return (U)st.st_size;
#endif
}
static U fn_file_read(U id,ByteBuf b,U off,U n){
    N32Handle *h=n32_get(id,false);
    if(h->writing||off>b.n||n>b.n-off)fail("invalid read range");
    U got=n?fread(b.p+off,1,n,h->file):0;
    if(ferror(h->file))fail("read failed");
    return got;
}
static U fn_file_write(U id,D data){
    N32Handle *h=n32_get(id,false);
    if(!h->writing||(data.n&&fwrite(data.p,1,data.n,h->file)!=data.n))fail("write failed");
    return data.n;
}
static U fn_file_close(U id){
    N32Handle *h=n32_get(id,false);
    if(fclose(h->file))fail("close failed");
    h->id=0;return 0;
}
static char *n32_join(const char *dir,const char *leaf){
    size_t n=strlen(dir),m=strlen(leaf);
    char *s=malloc(n+m+2);
    if(!s)fail("out of memory");
    memcpy(s,dir,n);
#ifdef _WIN32
    if(s[n-1]!='/'&&s[n-1]!='\\')s[n++]='\\';
#else
    if(s[n-1]!='/')s[n++]='/';
#endif
    memcpy(s+n,leaf,m+1);return s;
}
static N32Dir *n32_push(N32Dir *parent,char *path){
    N32Dir *p=calloc(1,sizeof *p);
    if(!p)fail("out of memory");
    p->parent=parent;p->path=path;p->depth=parent?parent->depth+1:1;
    if(p->depth>128)fail("directory too deep");
#ifdef _WIN32
    wchar_t *root=n32_wide(path);
    DWORD flags=GetFileAttributesW(root);
    free(root);
    if(flags==INVALID_FILE_ATTRIBUTES || !(flags&FILE_ATTRIBUTE_DIRECTORY) ||
       (flags&FILE_ATTRIBUTE_REPARSE_POINT))fail("invalid directory");
    char *glob=n32_join(path,"*");
    wchar_t *w=n32_wide(glob);
    p->dir=FindFirstFileW(w,&p->data);p->first=true;
    if(p->dir==INVALID_HANDLE_VALUE&&GetLastError()!=ERROR_FILE_NOT_FOUND)fail("cannot list directory");
    free(w);free(glob);
#else
    int fd=open(path,O_RDONLY|O_DIRECTORY|O_NOFOLLOW);
    if(fd<0||!(p->dir=fdopendir(fd)))fail("cannot list directory");
#endif
    return p;
}
static N32Dir *n32_pop(N32Dir *p){
    N32Dir *parent=p->parent;
#ifdef _WIN32
    if(p->dir!=INVALID_HANDLE_VALUE)FindClose(p->dir);
#else
    closedir(p->dir);
#endif
    free(p->path);free(p);return parent;
}
static U fn_walk_open(D root){
    N32Handle *h=n32_new(true);
    h->dir=n32_push(NULL,n32_path(root));return h->id;
}
static U fn_walk_next(U id,ByteBuf out){
    N32Handle *h=n32_get(id,true);
    while(h->dir){
        N32Dir *p=h->dir;
#ifdef _WIN32
        if(p->dir==INVALID_HANDLE_VALUE){h->dir=n32_pop(p);continue;}
        if(!p->first&&!FindNextFileW(p->dir,&p->data)){
            if(GetLastError()!=ERROR_NO_MORE_FILES)fail("directory read failed");
            h->dir=n32_pop(p);continue;
        }
        p->first=false;
        if(p->data.dwFileAttributes&FILE_ATTRIBUTE_REPARSE_POINT)continue;
        char *s=n32_utf8(p->data.cFileName);
        if(!strcmp(s,".")||!strcmp(s,"..")){free(s);continue;}
        char *path=n32_join(p->path,s);free(s);
        bool directory=(p->data.dwFileAttributes&FILE_ATTRIBUTE_DIRECTORY)!=0;
#else
        errno=0;
        struct dirent *e=readdir(p->dir);
        if(!e){
            if(errno)fail("directory read failed");
            h->dir=n32_pop(p);continue;
        }
        char *s=e->d_name;
        if(!strcmp(s,".")||!strcmp(s,".."))continue;
        struct stat st;
        if(fstatat(dirfd(p->dir),s,&st,AT_SYMLINK_NOFOLLOW))fail("stat failed");
        bool directory=S_ISDIR(st.st_mode);
        if(!directory&&!S_ISREG(st.st_mode))continue;
        char *path=n32_join(p->path,s);
#endif
        if(directory){h->dir=n32_push(p,path);continue;}
        size_t n=strlen(path);
        if(n>out.n)fail("path too long");
        memcpy(out.p,path,n);free(path);return n;
    }
    return 0;
}
static U fn_walk_close(U id){
    N32Handle *h=n32_get(id,true);
    while(h->dir)h->dir=n32_pop(h->dir);
    h->id=0;return 0;
}
static U fn_exit_with(U status){
    if(status>255)fail("bad exit code");
    exit(fflush(stdout)||ferror(stdout)?1:(int)status);
}
static bool fn_bytes_equal(D x,D y){return equal(x,y);}
static void n34_write(D d){
    if(d.n&&fwrite(d.p,1,d.n,stdout)!=d.n)fail("byte write failed");
}
static U fn_path_kind(D path){
    char *p=n32_path(path);
#ifdef _WIN32
    wchar_t *w=n32_wide(p);
    DWORD a=GetFileAttributesW(w);
    free(w);free(p);
    if(a==INVALID_FILE_ATTRIBUTES)return 0;
    if(a&FILE_ATTRIBUTE_REPARSE_POINT)return 3;
    return (a&FILE_ATTRIBUTE_DIRECTORY)?2:1;
#else
    struct stat st;
    int rc=lstat(p,&st);
    free(p);
    if(rc)return 0;
    return S_ISREG(st.st_mode)?1:S_ISDIR(st.st_mode)?2:3;
#endif
}
