// c++ -O3 -std=c++17 -pthread seven.cpp -o seven
// ./seven [number-of-workers]          (defaults to 2)
// Searches smallest colour-complete cubic 7-poles. No external libraries.
// One row per even k = n - 7. The witness with n = 21 is a positive control.
//
// Any five terminal colours can be prescribed, because two nonzero Klein
// group elements can have any desired sum. So a complete 7-pole cannot
// have a free edge or two terminals at one vertex. A separate component
// with 1..3 terminals would violate this freedom (the colours on it must
// sum to zero); terminal-free components can be dropped in a minimum.
// Three consecutive terminal vertices are impossible: prescribe a,b,a
// with a != b, forcing the same third colour on both internal edges.
//
// Delete terminals and suppress the resulting degree-two vertices. Each
// core edge gets 0, 1 or 2 subdivision marks. A loop with 0 is uncolourable,
// with 2 fails when both terminals have the same colour, and with 1 is a
// digon that can be replaced by a terminal without changing the support.
// Hence a minimum has a connected loopless cubic core, parallel edges OK.
// At most two marked edges meet anywhere, so at most k edges are marked;
// k is even and 7 <= 2k. Search k = 4,6,8,10,12. The search does not
// need any stronger lower bound. Terminal permutations preserve completeness.
#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <thread>
#include <vector>

using namespace std;
using U = uint64_t;
struct Edge {int u,v;};
using Graph = vector<Edge>;

// Breadth-first discovery labelling, extending one adjacency row at a time.
// A previously unseen neighbour gets the next consecutive index. Equal
// neighbours are allowed. Every connected loopless cubic multigraph admits
// this labelling. Deduplicate by the full list of sorted adjacency rows:
// even failure to identify some isomorphisms could only add duplicate work.
struct Cores {
    int k;
    vector<vector<int>> adj;
    vector<Graph> graphs;
    set<string> seen;
    int order[14], label[14];
    string best;

    // Try all roots and all orders in which new neighbours can be discovered.
    void canonical(int i, int size, string& prefix) {
        if (!best.empty() && best.compare(0, prefix.size(), prefix) < 0) return;
        if (i==k) {best=prefix; return;}
        int u=order[i], to[3], n=0;
        for (int v:adj[u]) if (label[v]<0 && find(to,to+n,v)==to+n) to[n++]=v;
        // The generator makes each adjacency row nondecreasing.
        do {
            for (int j=0;j<n;j++) {order[size+j]=to[j]; label[to[j]]=size+j;}
            int a=label[adj[u][0]], b=label[adj[u][1]], c=label[adj[u][2]];
            if(a>b)swap(a,b);
            if(b>c)swap(b,c);
            if(a>b)swap(a,b);
            prefix.push_back('A'+a); prefix.push_back('A'+b); prefix.push_back('A'+c);
            canonical(i+1, size+n, prefix);
            prefix.resize(3*i);
            for(int j=0;j<n;j++) label[to[j]]=-1;
        } while(next_permutation(to,to+n));
    }
    void record() {
        best.clear();
        string prefix;
        for(int root=0;root<k;root++) {
            order[0]=root; label[root]=0;
            canonical(0,1,prefix);
            label[root]=-1;
        }
        if (!seen.insert(best).second) return;
        Graph g;
        for(int i=0;i<k;i++) for(int j:adj[i]) if(i<j) g.push_back({i,j});
        assert(int(g.size())==3*k/2);
        graphs.push_back(g);
    }
    void generate(int i,int last,int lower) {
        if(i==k) {record();return;}
        if(i>last)return;
        if(adj[i].size()==3) {generate(i+1,last,i+2);return;}
        for(int j=lower;j<=min(k-1,last+1);j++) if(adj[j].size()<3) {
            adj[i].push_back(j); adj[j].push_back(i);
            generate(i,max(last,j),j);
            adj[i].pop_back(); adj[j].pop_back();
        }
    }
    Cores(int n): k(n),adj(k) {
        fill(label,label+k,-1);
        generate(0,0,1);
    }
};

// Representatives under the six global permutations of the colours.
// Parity is equivalent to the XOR of the seven terminal colours being zero.
// word[s][mask] is the XOR of the colours in the indicated subset.
struct Words {
    int count=0;
    unsigned char word[91][128]{};
    void generate(int i,int x,int used,int* w) {
        if(i==7) {
            if(x) return;
            assert(count<91);
            for(int mask=1;mask<128;mask++) {
                int bit=0;
                while(!(mask&(1<<bit))) bit++;
                word[count][mask]=word[count][mask^(1<<bit)]^w[bit];
            }
            count++;
            return;
        }
        for(int c=1;c<=min(3,used+1);c++) {
            w[i]=c;
            generate(i+1,x^c,max(used,c),w);
        }
    }
    Words() {int w[7];generate(0,0,0,w);assert(count==91);}
};
const Words words;

struct Stats {
    U tried=0, complete=0, checks=0, sampled=0;
    vector<int> example;
    array<U,92> firstFailure{};
};

// Independent cross-check on a deterministic sample. Expand every marked
// edge into a path and backtrack on permutations of the incident colours
// at every actual vertex. No linear equations or spanning-tree tables are
// used. Fix the first vertex by global colour symmetry, undoing the fix
// when recording the terminal words. Compare all 91 state decisions.
struct Direct {
    int n;
    // An ordinary entry indexes an edge variable shared with its neighbour.
    // Variables 0..6 are the seven terminal colours in marked-edge order.
    int slot[21][3]{}, degree[21]{}, var[35]{}, order[21]{};
    bool seen[1<<14]{};
    static constexpr int perm[6][4]={
        {0,1,2,3},{0,1,3,2},{0,2,1,3},{0,2,3,1},{0,3,1,2},{0,3,2,1}
    };
    void visit(int pos) {
        if(pos==n) {
            for(const auto& p:perm) {
                int word=0;
                for(int i=0;i<7;i++)word|=p[var[i]]<<(2*i);
                seen[word]=true;
            }
            return;
        }
        int v=order[pos];
        int &a=var[slot[v][0]], &b=var[slot[v][1]], &c=var[slot[v][2]];
        int x=a,y=b,z=c;
        for(int j=0;j<(pos==0?1:6);j++) {
            if((x&&x!=perm[j][1])||(y&&y!=perm[j][2])||(z&&z!=perm[j][3])) continue;
            a=perm[j][1]; b=perm[j][2]; c=perm[j][3];
            visit(pos+1);
        }
        a=x; b=y; c=z;
    }
    Direct(int k,const Graph& g,const int* marks):n(k) {
        int id=7;
        vector<vector<int>> adj(k+7);
        auto connect=[&](int a,int b) {
            slot[a][degree[a]++]=id;
            slot[b][degree[b]++]=id++;
            adj[a].push_back(b); adj[b].push_back(a);
        };
        int e=0;
        for(auto [u,v]:g) {
            for(int j=0;j<marks[e];j++) {
                slot[n][degree[n]++]=n-k;
                connect(u,n);
                u=n++;
            }
            connect(u,v);
            e++;
        }
        assert(n==k+7 && id<=35);
        bool queued[21]{};
        queued[0]=true;
        int size=1;
        for(int i=0;i<size;i++) {
            int u=order[i];
            assert(degree[u]==3);
            for(int v:adj[u]) if(!queued[v]) {
                order[size++]=v;
                queued[v]=true;
            }
        }
        assert(size==n);
        visit(0);
    }
    bool accepts(int s) const {
        int word=0;
        for(int i=0;i<7;i++)word|=words.word[s][1<<i]<<(2*i);
        return seen[word];
    }
};

// A terminal on an edge changes the colour by XOR with that terminal.
// At a cubic vertex, three nonzero colours are distinct iff their XOR is zero.
// Choose one parent edge per nonroot vertex, forming a spanning tree with
// parent indices smaller than child indices. On every nontree edge choose
// the colour at its lower-index endpoint freely in {1,2,3}. All other edge
// colours are then determined by the XOR equations, from leaves to root;
// the root equation follows from boundary parity. A valid extension exists
// iff one assignment to the free colours makes every edge segment nonzero.
//
// Every segment colour is a fixed XOR of free colours plus an XOR of terminal
// colours. Precompute the first part as bitsets, one bit per free assignment.
// The second part changes with each marking, represented by a 7-bit subset.
struct Search {
    static constexpr int maxK=14, maxE=21, maxChunks=(6561+63)/64;
    int k,l,chunks;
    const Graph& g;
    int parent[maxK], marks[maxE]{};
    U allowed[maxE][4][maxChunks]{};
    Stats stats;

    Search(int n,const Graph& graph):k(n),l(graph.size()),g(graph) {
        assert(k<=maxK && l==3*k/2);
        fill(parent,parent+k,-1);
        int next=1;
        for(int e=0;e<l;e++) {
            auto [u,v]=g[e];
            assert(u<v && v<k);
            if(parent[v]<0) parent[v]=e;
        }
        for(int i=1;i<k;i++) assert(parent[i]>=0);
        for(int e=0;e<l;e++) if(parent[g[e].v]!=e) next*=3;
        chunks=(next+63)/64;
        for(int f=0;f<next;f++) {
            int x=f, vertex[maxK]{}, base[maxE]{};
            for(int e=0;e<l;e++) {
                auto [u,v]=g[e];
                if(parent[v]==e) continue;
                base[e]=1+x%3; x/=3;
                vertex[u]^=base[e]; vertex[v]^=base[e];
            }
            for(int v=k-1;v>=1;v--) {
                int e=parent[v];
                base[e]=vertex[v];
                vertex[g[e].u]^=vertex[v];
            }
            assert(vertex[0]==0);
            for(int e=0;e<l;e++) for(int c=0;c<4;c++)
                if(base[e]!=c) allowed[e][c][f/64]|=U(1)<<(f%64);
        }
    }
    bool evaluate(const Direct* audit=nullptr) {
        int vertex[maxK]{}, offset[maxE]{}, shift[maxE]{}, t=0;
        for(int e=0;e<l;e++) {
            int m=marks[e];
            if(m) {
                shift[e]=((1<<m)-1)<<t;
                vertex[g[e].v]^=shift[e];
                t+=m;
            }
        }
        assert(t==7);
        for(int v=k-1;v>=1;v--) {
            int e=parent[v];
            offset[e]=vertex[v];
            vertex[g[e].u]^=vertex[v];
        }
        assert(vertex[0]==127);
        // Nontree initial segments were already chosen nonzero. Each of the
        // k-1 tree edges needs its initial test. Each mark adds one more test.
        int idx[maxK+6], subset[maxK+6], r=0;
        for(int e=0;e<l;e++) {
            if(parent[g[e].v]==e) {
                idx[r]=e; subset[r++]=offset[e];
            }
            int a=shift[e], mask=offset[e];
            while(a) {
                mask^=a&-a; a&=a-1;
                idx[r]=e; subset[r++]=mask;
            }
        }
        assert(r==k+6);
        int first=91;
        for(int s=0;s<91;s++) {
            const U* tests[maxK+6];
            for(int j=0;j<r;j++) tests[j]=allowed[idx[j]][words.word[s][subset[j]]];
            bool ok=false;
            for(int i=0;i<chunks;i++) {
                U bits=tests[0][i];
                for(int j=1;j<r && bits;j++) bits&=tests[j][i];
                if(bits) {ok=true;break;}
            }
            if(audit && audit->accepts(s)!=ok) {
                cerr<<"Direct check failed at state "<<s+1<<endl;
                abort();
            }
            if(!ok && first==91) {
                first=s;
                if(!audit)break;
            }
        }
        stats.firstFailure[first]++;
        stats.checks+=min(first+1,91);
        return first==91;
    }
    bool auditedEvaluation() {
        Direct direct(k,g,marks);
        stats.sampled++;
        return evaluate(&direct);
    }

    // Completeness lets us prescribe any five terminal colours. There can
    // be at most two marked incident edges (give the three near terminals
    // one common colour). Doubles cannot meet: prescribe the same two
    // distinct colours from near to far on both, forcing the same colour
    // at the shared vertex. A double and a single may meet.
    void choose(int start,int left,int touched,int full,int doubles) {
        if(left==0) {
            stats.tried++;
            bool complete=stats.tried%65537==1?auditedEvaluation():evaluate();
            if(complete) {
                stats.complete++;
                if(stats.example.empty())stats.example.assign(marks,marks+l);
            }
            return;
        }
        for(int e=start;2*(l-e)>=left;e++) {
            auto [u,v]=g[e];
            int ends=(1<<u)|(1<<v);
            if(full&ends)continue;
            int newFull=full|(touched&ends);
            marks[e]=1;
            choose(e+1,left-1,touched|ends,newFull,doubles);
            if(left>=2 && !(doubles&ends)) {
                marks[e]=2;
                choose(e+1,left-2,touched|ends,newFull,doubles|ends);
            }
            marks[e]=0;
        }
    }
};

void run(int k,int workers) {
    Cores cores(k);
    int count=cores.graphs.size();
    cout<<"k="<<k<<" cores="<<count<<endl;
    vector<Stats> result(count);
    vector<thread> pool;
    atomic<int> task(0);
    for(int i=0;i<workers;i++) pool.emplace_back([&]{
        for(;;) {
            int id=task++;
            if(id>=count) break;
            Search s(k,cores.graphs[id]);
            s.choose(0,7,0,0,0);
            result[id]=s.stats;
        }
    });
    for(auto& th:pool)th.join();
    Stats total;
    for(int i=0;i<count;i++) {
        const Stats& t=result[i];
        if(!total.complete && t.complete) {
            cout<<"Witness edges (u,v,marks)";
            int j=0;
            for(auto [u,v]:cores.graphs[i])cout<<" ("<<u<<","<<v<<","<<t.example[j++]<<")";
            cout<<endl;
        }
        total.tried+=t.tried; total.complete+=t.complete; total.checks+=t.checks;
        total.sampled+=t.sampled;
        for(int j=0;j<=91;j++)total.firstFailure[j]+=t.firstFailure[j];
    }
    cout<<"n="<<k+7<<" tried="<<total.tried<<" complete="<<total.complete
        <<" checks_through_first_failure="<<total.checks<<" direct_samples="<<total.sampled<<endl;
    cout<<"First failed state (#1..91) and successes:";
    for(U n:total.firstFailure)cout<<" "<<n;
    cout<<endl;
}
int main(int argc,char** argv) {
    int workers=argc>=2?max(1,atoi(argv[1])):2;
    // Same positive control as two successive ten-vertex extensions of
    // the single vertex with three terminals. Each mark adds a vertex.
    const Graph witness={
        {0,1},{0,2},{0,3},{1,4},{1,5},{2,6},{2,7},{3,5},{3,8},{4,5},
        {4,6},{6,8},{7,9},{7,10},{8,11},{9,11},{9,12},{10,12},{10,13},{11,13},{12,13}
    };
    const int marks[]={0,0,0,1,1,0,0,1,0,0,0,0,0,1,0,1,0,1,0,0,1};
    Search control(14,witness);
    copy(marks,marks+21,control.marks);
    if(!control.auditedEvaluation())return 1;
    cout<<"21-vertex control passed all 91 states by both methods."<<endl;
    for(int k:{4,6,8,10,12})run(k,workers);
}
