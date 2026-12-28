#include<bits/stdc++.h>
using namespace std;
constexpr int W=1501,H=901,S=W*H,N=2*S;
int X(int p){return p%W;}int Y(int p){return p%S/W;}
struct Node{int fixed,block,hist,own;};
Node grid[N+S];
int pressure[N],done[N],D[N],seen[N],par[N],stamp;
int dirs[]={1,-1,W,-W,1+W,1-W,W-1,-W-1};
vector<int> nearT,nearV,nearVV;
struct Pin {int p,l;string ref;};
struct Edge{Pin a,b;vector<int> path;bool bad=true;};
struct Net{int id;string name;vector<Pin> pins;vector<Edge> edges;};
map<string,Net> nets;
void mark(Node &n,int id){if(!n.fixed)n.fixed=id;else if(n.fixed!=id)n.fixed=-1;}
void fixed(int id,double x,double y,double a,double b,double r,int l,bool pad){
 for(int i=max(0,int((x-a-r-1)*10));i<=min(W-1,int((x+a+r+1)*10));i++)
 for(int j=max(0,int((y-b-r-1)*10));j<=min(H-1,int((y+b+r+1)*10));j++){
 double d=hypot(max(0.,abs(x-i*.1)-a),max(0.,abs(y-j*.1)-b))-r;
 int p=j*W+i;
 if(d<.27)for(int k=0;k<2;k++)if(l&(1<<k))mark(grid[p+k*S],id);
 if(d<.49)mark(grid[N+p],pad?-1:id);
 }
}
void imprint(Edge&e,int s){
 int last=-1;
 for(int p:e.path){
  for(int k:nearT)grid[p+k].block+=s;
  for(int k:nearV)grid[N+p%S+k].block+=s;
  if(last!=-1&&last/S!=p/S){
   for(int k:nearV)for(int l:{0,S})grid[p%S+l+k].block+=s;
   for(int k:nearVV)grid[N+p%S+k].block+=s;
  }
  last=p;
 }
}
struct Item{int f,g,v;bool operator<(const Item&o)const{return f!=o.f?f>o.f:g<o.g;}};
int price,iter; int minx,maxx,miny,maxy;
bool route(Edge&e,int id){
 ++stamp;priority_queue<Item> pq;
 bool filter=(e.b.ref[0]=='C'&&e.a.ref.starts_with("U1.")&&e.b.l==1&&e.b.ref!="C2.1");
 int goal=e.b.p;
 int margin=iter%8==7?200:70;
 minx=min(X(goal),X(e.a.p))-margin;maxx=max(X(goal),X(e.a.p))+margin;
 miny=min(Y(goal),Y(e.a.p))-margin;maxy=max(Y(goal),Y(e.a.p))+margin;
 auto relax=[&](int u,int g,int parent){
  if(done[u]==stamp)return;if(seen[u]==stamp&&g>=D[u])return;
  int dx=abs(X(goal)-X(u)),dy=abs(Y(goal)-Y(u));
  D[u]=g;seen[u]=stamp;par[u]=parent;
  pq.push({g+14*max(dx,dy)+5*min(dx,dy),g,u});
 };
 auto ok=[&](int p){return X(p)>=minx&&X(p)<=maxx&&Y(p)>=miny&&Y(p)<=maxy&&(!grid[p].fixed||grid[p].fixed==id);};
 for(int l=0;l<2;l++)if(e.a.l&(1<<l)){
  int v=e.a.p+l*S;if(ok(v))relax(v,0,-1);
 }
 while(!pq.empty()){
  auto [f,g,v]=pq.top();pq.pop();if(D[v]!=g)continue;done[v]=stamp;
  if(v%S==goal&&(e.b.l&(1<<(v/S)))){
   e.path.clear();
   for(int p=v;p!=-1;p=par[p])e.path.push_back(p);
   return true;
  }
  for(int k=0;k<8;k++){
   int u=v+dirs[k];if(!ok(u))continue;
   Node&n=grid[u];
   int c=(k<4?10:14)+(par[v]!=-1&&v-par[v]!=dirs[k]?14:0);
   if(n.own)c=5;
   relax(u,g+c+n.hist+(n.block?price:0),v);
  }
  int u=v<S?v+S:v-S;Node&n=grid[N+v%S];
  if((!filter||e.a.ref=="U1.21")&&ok(u)&&!n.fixed&&n.own>=0)
   relax(u,g+(n.own?4:280)+n.hist+(n.block?price*4:0)+grid[u].hist+(grid[u].block?price:0),v);
 }
 return false;
}
void own(Edge&e,int s){
 int last=-1;
 for(int p:e.path){
  grid[p].own+=s;
  if(last>=0&&p/S!=last/S){
   for(int k:nearVV)if(k)grid[N+p%S+k].own-=s;
   grid[N+p%S].own+=s;
  }
  last=p;
 }
}
int main(){
 for(int y=-9;y<=9;y++)for(int x=-9;x<=9;x++){
  int d=x*x+y*y,k=x+y*W;
  if(d<13)nearT.push_back(k);
  if(d<32)nearV.push_back(k);
  if(d<73)nearVV.push_back(k);
 }
 for(int p=0;p<S;p++)if(min({X(p),Y(p),W-1-X(p),H-1-Y(p)})<8)
  grid[p].fixed=grid[p+S].fixed=grid[p+N].fixed=-1;
 for(int x:{5,145})for(int y:{5,85})fixed(-1,x,y,0,0,3.7,3,true);
 for(int x:{46,110})fixed(-1,x+.5,24.5,2.5,1.,0,3,true);
 fixed(-1,139,61,5,1.85,0,3,true);
 string n,ref;double x,y,w,h;int l;
 while(cin>>n>>ref>>x>>y>>w>>h>>l){
  Net&a=nets[n];a.name=n;if(!a.id)a.id=nets.size();
  fixed(a.id,x,y,w/2,h/2,0,l,true);
  if(n!="-"&&!(n=="GND"&&(ref=="U5.6"||ref=="C25.2"||ref=="C26.2"||ref=="C29.2"||(ref[0]=='Q'&&y<10))))
   a.pins.push_back({int(round(x*10)+W*round(y*10)),l,ref});
 }
 ifstream in("v36/fixed");string t;double a,b;
 set<string> locked={"-"};
 while(in>>t>>n>>l>>w>>x>>y>>a>>b){
  if(n!="GND")locked.insert(n);
  int count=t=="V"?1:max(1,int(hypot(a-x,b-y)*2));
  for(int i=0;i<=count;i++){
   double f=t=="V"?0.:double(i)/count;
   fixed(nets[n].id,(x+(a-x)*f)/10,(y+(b-y)*f)/10,0,0,w/2+(n=="+85V"&&w>=3?.62:0),l,t=="V");
  }
 }

 vector<Net*> order;
 ifstream initial("v36/solution");
 string line;Edge *e=nullptr;
 while(getline(initial,line)){
  istringstream stream(line);stream>>t>>n;
  if(t=="#"){
   string a,b;stream>>a>>b;auto&net=nets.at(n);
   Pin pa{},pb{};
   for(auto p:net.pins){if(p.ref==a)pa=p;if(p.ref==b)pb=p;}
   assert(pa.p&&pb.p);net.edges.push_back({pb,pa});e=&net.edges.back();e->bad=false;
  }else{
   int x,y,a,b;stream>>l>>w>>x>>y>>a>>b;
   if(t=="V")continue;
   int v=x+y*W+(l-1)*S;
   if(e->path.empty()||e->path.back()!=v)e->path.push_back(v);
   int k=(a>x)-(a<x)+W*((b>y)-(b<y));
   for(int i=0;i<max(abs(a-x),abs(b-y));i++)e->path.push_back(v+=k);
  }
 }
 for(auto&[k,n]:nets)if(!n.edges.empty()){
  order.push_back(&n);for(auto&e:n.edges){
   bool valid=e.path.size();
   int prev=-1;
   for(int v:e.path){
     if(grid[v].fixed && grid[v].fixed!=n.id)valid=false;
     if(prev>=0&&prev/S!=v/S&&grid[N+v%S].fixed)valid=false;
     prev=v;
   }
   for(auto p:{e.a,e.b})if(p.ref.starts_with("P1.")||p.ref.starts_with("D4.")||p.ref.starts_with("C2."))valid=false; if(!valid){e.path.clear();e.bad=true;}
   imprint(e,1);
  }
 }
 mt19937 rng(85);
 int best=INT_MAX;
 for(iter=0;iter<1100;iter++){
  price=min(2500,min(700,170+iter*2));
  shuffle(order.begin(),order.end(),rng);
  if(!iter)stable_sort(order.begin(),order.end(),[](Net*a,Net*b){
   auto m=[](Net*q){for(auto p:q->pins)if(p.ref.starts_with("U1."))return 0;return 1;};return m(a)<m(b);});
  for(auto q:order){
   if(iter%4==2)for(auto&e:q->edges)if(!e.bad)for(int v:e.path)if(pressure[v]>iter&&rng()%5==0){e.bad=true;break;}
   if(none_of(q->edges.begin(),q->edges.end(),[](Edge&e){return e.bad;}))continue;
   for(auto&e:q->edges){imprint(e,-1);if(!e.bad)own(e,1);}
   for(auto&e:q->edges)if(e.bad){
    bool solved=false;
    if(q->name!="A7"&&iter%21!=0&&!e.path.empty()){
     int first=-1,last=-1;
     for(int j=0;j<(int)e.path.size();j++){
      int p=e.path[j];
      if(grid[p].block||((j>0&&p/S!=e.path[j-1]/S)&&grid[N+p%S].block)){
       if(first<0)first=j;
       last=j;
      }
     }
     if(first>=0){
      int m=15+rng()%75;
      int lo=max(0,first-m),hi=min(int(e.path.size())-1,last+m);
      auto pin=[](int p){return Pin{p%S,1<<(p/S),"."};};
      Edge sub{pin(e.path[lo]),pin(e.path[hi])};
      if(route(sub,q->id)){
       reverse(sub.path.begin(),sub.path.end());
       e.path.erase(e.path.begin()+lo,e.path.begin()+hi+1);
       e.path.insert(e.path.begin()+lo,sub.path.begin(),sub.path.end());
       solved=true;
      }
     }
    }
    if(!solved&&!route(e,q->id)){
     cerr<<"unreachable "<<q->name<<" "<<e.a.ref<<" "<<e.b.ref<<endl;
     if(e.path.empty()){iter+=7;if(!route(e,q->id))return 2;iter-=7;}
    }
    own(e,1);
   }
   for(auto&e:q->edges){own(e,-1);imprint(e,1);}
  }
  int errors=0,cost=0,vias=0;
  for(auto q:order){
   for(auto&e:q->edges)imprint(e,-1);
   for(auto&e:q->edges){
    e.bad=false;int last=-1;
    for(int v:e.path){
     if(grid[v].block){
      e.bad=true;cost++;grid[v].hist+=16;
      if(iter%4==1)for(int j=-9;j<=9;j++)for(int i=-9;i<=9;i++){
       int z=v+W*j+i;
       if(z>=0&&z<N){pressure[z]=iter+2;grid[z].hist++;}
      }
      for(int k:dirs)grid[v+k].hist+=4;
     }
     if(last!=-1&&last/S!=v/S){
      vias++;auto&n=grid[N+v%S];
      if(n.block){e.bad=true;cost+=4;n.hist+=85;}
     }
     last=v;
    }
    errors+=e.bad;
   }
   for(auto&e:q->edges)imprint(e,1);
  }
  cerr<<iter<<" "<<errors<<" "<<cost<<" "<<vias<<endl;
  if(errors*100+cost<best){
   best=errors*100+cost;
   ofstream out("v37/temporary");set<int> emitted;
   for(auto q:order)for(auto&e:q->edges){
    out<<"# "<<q->name<<" "<<e.a.ref<<" "<<e.b.ref<<" "<<e.bad<<" "<<e.path.size()<<"\n";
    if(e.path.empty())continue;
    int last=e.path[0];
    for(int j=1;j<(int)e.path.size();j++){
     int p=e.path[j],prev=e.path[j-1];
     if(p/S!=prev/S){
      if(emitted.insert(p%S).second)out<<"V "<<q->name<<" 3 0.6 "<<X(p)<<" "<<Y(p)<<" 0 0\n";
      last=p;
     }else if(j+1==e.path.size()||e.path[j+1]-p!=p-prev){
      out<<"L "<<q->name<<" "<<1+p/S<<" 0.2 "<<X(last)<<" "<<Y(last)<<" "<<X(p)<<" "<<Y(p)<<"\n";last=p;
     }
    }
   }
   out.close();rename("v37/temporary","v37/best");
  }
  if(!errors)break;
 }
}
