// Two-layer grid search. Coordinates are tenths of a millimetre.
#include<bits/stdc++.h>
using namespace std;
const int W=1501,H=901,S=W*H,N=S*2;
struct PairDist{
 float a=10,b=10;int owner=-1;
 void add(float d,int id){
  if(id==owner)a=min(a,d);
  else if(d<a){b=a;a=d;owner=id;}
  else b=min(b,d);
 }
 float get(int id){return owner==id?b:a;}
};
struct Cell{PairDist gap,clearance;int copper=0;bool noVia=false;
 bool ok(int id,float rad,float space){
  return gap.get(id)>=rad+space+.006 && clearance.get(id)>=rad+.006;
 }
}; vector<Cell> cells(N);
struct Pin{string ref;double x,y;int l;int idx(){return round(x*10)+W*round(y*10)+(l==2?S:0);}};
struct Net{string name;int id,group;float width,space;vector<Pin> pins;};
map<string,Net> nets;
int X(int v){return v%W;}int Y(int v){return v%S/W;}
void mark(int id,int layer,double x,double y,double w,double h,double rad,double space,bool pad=false){
 double ext=rad+2.3;
 for(int j=max(0,int((y-h-ext)*10));j<=min(H-1,int((y+h+ext)*10));j++)
 for(int i=max(0,int((x-w-ext)*10));i<=min(W-1,int((x+w+ext)*10));i++){
  double dx=max(0.,abs(i*.1-x)-w),dy=max(0.,abs(j*.1-y)-h);
  double d=sqrt(dx*dx+dy*dy)-rad;
  if(d>2.25)continue;
  for(int l=0;l<2;l++)if(layer&(1<<l)){
   Cell &c=cells[l*S+j*W+i];c.gap.add(d,id);c.clearance.add(d-space,id);
   if(pad&&d<.51)c.noVia=true;
   if(!pad&&d<=0)c.copper=id;
  }
 }
}
int dista[N],prevv[N],seen[N],stamp;
int delta[]={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
struct Node{int score,cost,v;bool operator<(const Node&o)const{return score!=o.score?score>o.score:cost<o.cost;}};
int strategy;
map<string,string> parent;
map<string,vector<int>> tree;
string root(string a){
 if(!parent.count(a)||parent[a]==a)return a;
 return parent[a]=root(parent[a]);
}
void join(string a,string b){
 a=root(a);b=root(b);if(a==b)return;
 if(tree[a].size()<tree[b].size())swap(a,b);
 tree[a].insert(tree[a].end(),tree[b].begin(),tree[b].end());tree.erase(b);parent[b]=a;
}
int target[N];
bool repair=false;
bool route(Net& net,Pin a,Pin b,float width,float space,bool allowVia){
 ++stamp;
 if(root(a.ref)==root(b.ref))return true;
 if(repair&&tree[root(a.ref)].size()>tree[root(b.ref)].size())swap(a,b);
 int id=net.id,goal=b.idx(),src=a.idx(),margin=ceil((width/2+(net.group==0?1.:.42))*10);
 auto heuristic=[&](int u){int x=abs(X(goal)-X(u)),y=abs(Y(goal)-Y(u));return 10*max(x,y)+4*min(x,y);};
 auto ok=[&](int u){return X(u)>=margin&&X(u)<W-margin&&Y(u)>=margin&&Y(u)<H-margin&&cells[u].ok(id,width/2,space);};
 priority_queue<Node> pq;
 auto relax=[&](int v,int from,int g){
  if(seen[v]==stamp&&dista[v]<=g)return;
  seen[v]=stamp;dista[v]=g;prevv[v]=from;
  pq.push({g+heuristic(v)*11/10,g,v});
 };
 if(ok(src))relax(src,-1,0);
 if(a.l==3&&ok(src+S))relax(src+S,-1,0);
 if(repair){
  for(int p:tree[root(a.ref)])if(ok(p))relax(p,-1,0);
  for(int p:tree[root(b.ref)])target[p]=stamp;
 }else if(!ok(goal)&&!(b.l==3&&ok(goal+S)))return false;
 int steps=0;
 while(!pq.empty()){
  auto [f,g,v]=pq.top();pq.pop();if(g!=dista[v])continue;
  if(++steps>(repair?410000:net.group==0?350000:70000))break;
  if(target[v]==stamp||v==goal||(b.l==3&&v==goal+S)){
   vector<int> path;for(int p=v;p!=-1;p=prevv[p])path.push_back(p);
   reverse(path.begin(),path.end());
   join(a.ref,b.ref);
   auto &pts=tree[root(a.ref)];pts.insert(pts.end(),path.begin(),path.end());
   int last=path[0];
   for(int i=0;i<(int)path.size();i++){
    int p=path[i];
    mark(id,1<<(p/S),X(p)*.1,Y(p)*.1,0,0,width/2,space);
    if(i==0)continue;
    if(p/S!=path[i-1]/S){
     mark(id,3,X(p)*.1,Y(p)*.1,0,0,.35,space,true);
     cout<<"V "<<net.name<<" 3 0.7 "<<X(p)<<' '<<Y(p)<<" 0 0\n";last=p;
    }else if(i+1==(int)path.size()||path[i+1]-p!=p-path[i-1]){
     cout<<"L "<<net.name<<' '<<1+p/S<<' '<<width<<' '<<X(last)<<' '<<Y(last)<<' '<<X(p)<<' '<<Y(p)<<'\n';last=p;
    }
   }
   return true;
  }
  for(int k=0;k<8;k++){
   int u=v+delta[k];if(!ok(u))continue;
   int cost=k<4?10:14;
   if(prevv[v]!=-1&&v-prevv[v]!=delta[k])cost+=17;
   if(cells[u].copper==id)cost=4;
   relax(u,v,g+cost);
  }
  int u=v<S?v+S:v-S;
  if(allowVia&&ok(u)&&!cells[v].noVia&&!cells[u].noVia&&cells[v].ok(id,.35,space)&&cells[u].ok(id,.35,space))
   relax(u,v,g+(strategy==2?850:490));
 }
 return false;
}
struct Link{Net*n;Pin a,b;double len;int rank;};
int main(int argc,char**argv){
 strategy=atoi(argv[1]);string name,ref;double x,y,w,h;int l,c;float width,space;
 while(cin>>name>>ref>>x>>y>>w>>h>>l>>c>>width>>space){
  auto&n=nets[name];if(!n.id)n.id=nets.size();
  n.name=name;n.group=c;n.width=width;n.space=space;n.pins.push_back({ref,x,y,l});
  mark(n.id,l,x,y,w/2,h/2,0,.18,true);
  int pt=n.pins.back().idx();tree[ref].push_back(pt);if(l==3)tree[ref].push_back(pt+S);
 }
 for(int i:{5,145})for(int j:{5,85})mark(-5,3,i,j,0,0,3.25,.85,true);
 for(auto &[key,n]:nets)for(auto&p:n.pins)if(p.ref=="U34.1"||p.ref=="U10.1"||p.ref=="U15.1"){
  double ax=0,ay=0;int count=0;
  for(auto &[k,m]:nets)for(auto&q:m.pins)if(q.ref.substr(0,4)==p.ref.substr(0,4)){ax+=q.x;ay+=q.y;count++;}
  mark(-4,3,ax/count,ay/count,p.ref=="U34.1"?4.8:2.4,.85,0,.18,true);
 }
 vector<Link> jobs;
 for(auto &[k,n]:nets)if(k!="-"){
  auto pins=n.pins;
  auto power=[](Pin p){return p.ref[0]!='R'&&(p.l==3||p.ref.substr(0,4)=="U10."||p.ref.substr(0,4)=="U15.");};
  if(n.group==0)stable_partition(pins.begin(),pins.end(),power);
  if(k=="GND")stable_partition(pins.begin(),pins.end(),[](Pin p){return p.y<=34&&p.l==3;});
  for(int i=1;i<(int)pins.size();i++){
   int a=0,b=i;double best=1e9;
   for(int j=0;j<i;j++)for(int u=i;u<(int)pins.size();u++){
    double d=hypot(pins[j].x-pins[u].x,pins[j].y-pins[u].y);
    if(n.group==0&&!power(pins[u]))d+=500;
    if(k=="GND"&&!(pins[u].y<=34&&pins[u].l==3))d+=500;
    if(d<best){best=d;a=j;b=u;}
   }
   swap(pins[b],pins[i]);Pin p=pins[a],q=pins[i];
   int rank=n.group;
   if(k=="GND"&&q.y<=34&&q.l==3)rank=0;
   if(rank==0&&!power(q))rank=1;
   jobs.push_back({&n,p,q,hypot(p.x-q.x,p.y-q.y),rank});
  }
 }
 auto priority=[](Link j){
  if(j.rank==0&&j.len<1.5)return -1;
  if(j.rank==0)return 0;
  if(j.rank==1)return 1;
  if(strategy==2)return j.len<8?2:j.rank+1;
  if(strategy==3)return j.rank==6?3:j.rank==4?2:j.rank+2;
  return j.rank;
 };
 stable_sort(jobs.begin(),jobs.end(),[&](Link a,Link b){
  if(priority(a)!=priority(b))return priority(a)<priority(b);
  return strategy==3&&priority(a)==0?a.len>b.len:a.len<b.len;
 });
 vector<Link> failed;
 for(auto j:jobs){
  Net&n=*j.n;float width=j.rank==0?2.5:n.group==0?.5:n.width;
  // Join each parallel pair before the trunk. Approach on its outside lead.
  bool pair=j.rank==0&&j.len<1.5;
  if(j.rank==0&&!pair){
   for(Pin* t:{&j.a,&j.b})if(t->ref.substr(0,4)=="U10."||t->ref.substr(0,4)=="U15."){
    for(auto p:n.pins)if(p.ref.substr(0,4)==t->ref.substr(0,4)&&(p.ref.back()=='1'||p.ref.back()=='4'))*t=p;
   }
  }
  bool done=pair?route(n,j.a,j.b,.75,.30,false):route(n,j.a,j.b,width,n.space,width<=1);
  if(!done&&j.rank==0)done=route(n,j.a,j.b,2.0,.30,false);
  if(!done&&j.rank==0)done=route(n,j.a,j.b,1.2,.30,false);
  if(!done&&j.rank==0)done=route(n,j.a,j.b,.8,.30,false);
  if(!done&&j.rank!=0&&width>.25)done=route(n,j.a,j.b,.25,min(.3f,n.space),true);
  if(!done&&j.rank!=0)done=route(n,j.a,j.b,.18,.18,true);
  if(!done)failed.push_back(j);
 }
 repair=true;
 for(auto j:failed){
  Net& n=*j.n;
  if(j.rank==0)route(n,j.a,j.b,1.2,.3,false);
  else route(n,j.a,j.b,min(.25f,n.width),.18,true);
 }
 for(auto j:jobs)cerr<<j.n->name<<" "<<j.a.ref<<" "<<j.b.ref<<" "<<(root(j.a.ref)==root(j.b.ref))<<" "<<j.rank<<"\n";
}
