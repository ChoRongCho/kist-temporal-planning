// NumPy RandomState and CPython Random use separate MT19937 streams upstream.
#pragma once
#include <array>
#include <cstdint>
#include <cmath>
#include <set>
#include <stdexcept>
#include <vector>

namespace tp {
class MT19937 {
    std::array<uint32_t,624> state{};
    int index=624;
public:
    explicit MT19937(uint32_t value=0) { seed(value); }
    void seed(uint32_t value) {
        state[0]=value;
        for (uint32_t i=1;i<624;++i) state[i]=1812433253U*(state[i-1]^(state[i-1]>>30))+i;
        index=624;
    }
    void python_seed(uint64_t value) {
        seed(19650218U);
        uint32_t key[2]={uint32_t(value),uint32_t(value>>32)};
        int length=key[1]?2:1,i=1,j=0;
        for(int k=624;k;--k) {
            state[i]=(state[i]^((state[i-1]^(state[i-1]>>30))*1664525U))+key[j]+uint32_t(j);
            if(++i>=624){state[0]=state[623];i=1;}
            if(++j>=length)j=0;
        }
        for(int k=623;k;--k) {
            state[i]=(state[i]^((state[i-1]^(state[i-1]>>30))*1566083941U))-uint32_t(i);
            if(++i>=624){state[0]=state[623];i=1;}
        }
        state[0]=0x80000000U; index=624;
    }
    uint32_t next() {
        if(index>=624) {
            for(int i=0;i<624;++i) {
                uint32_t y=(state[i]&0x80000000U)|(state[(i+1)%624]&0x7fffffffU);
                state[i]=state[(i+397)%624]^(y>>1)^((y&1)?0x9908b0dfU:0);
            }
            index=0;
        }
        uint32_t y=state[index++];
        y^=y>>11; y^=(y<<7)&0x9d2c5680U; y^=(y<<15)&0xefc60000U; y^=y>>18;
        return y;
    }
    double uniform() {
        uint32_t a=next()>>5,b=next()>>6;
        return (a*67108864.0+b)/9007199254740992.0;
    }
    uint32_t below(uint32_t n) {
        if(!n)throw std::runtime_error("Empty random range");
        int bits=0; for(uint32_t x=n;x;x>>=1)++bits;
        uint32_t r;
        do {r=next()>>(32-bits);} while(r>=n);
        return r;
    }
    std::vector<int> sample(int n,int k) {
        if(k<0||k>n)throw std::runtime_error("Invalid sample size");
        int setsize=21;
        if(k>5){int power=1;while(power<k*3)power*=4;setsize+=power;}
        std::vector<int> result;
        if(n<=setsize) {
            std::vector<int> pool(n); for(int i=0;i<n;++i)pool[i]=i;
            for(int i=0;i<k;++i){int j=below(n-i);result.push_back(pool[j]);pool[j]=pool[n-i-1];}
        } else {
            std::set<int> selected;
            for(int i=0;i<k;++i){int j;do{j=below(n);}while(selected.count(j));selected.insert(j);result.push_back(j);}
        }
        return result;
    }
};
struct Random {
    MT19937 numpy,python,leaf;
    Random(){seed(0);}
    void seed(uint64_t value){numpy.seed(uint32_t(value));python.python_seed(value); leaf.python_seed(value ^ 0x6c656166ULL);}
};
} // namespace tp
