import numpy as np
from numba import njit
import faiss
import time
import os
from core_aspe import ASPE_Engine
from core_pq import PQ_Engine

#Sift1M解析工具
def read_fvecs(filename,num_samples=None):
    x=np.fromfile(filename,dtype=np.float32)
    if x.size==0:
        return np.empty((0,0))
    d=int(x.view(np.int32)[0])
    data=x.reshape(-1,d+1)[:,1:]
    if num_samples is not None:
        data=data[:num_samples]
    return np.copy(data)

DIM=128
K_CENTROIDS=256
BLIND_FACTOR=2.0
M_CANDIDATES=[16,32,64]
N_TOTAL=1000000

@njit
def fast_score_calc(m,N_TOTAL,lookup_table,quantized_database):
    scores=np.zeros(N_TOTAL,dtype=np.float32)
    for idx in range(N_TOTAL):
        for i in range(m):
            scores[idx]+=lookup_table[i,quantized_database[idx,i]]
    return scores

print("Sift1M广域网真实压测")

base_path='sift/sift_base.fvecs'
query_path='sift/sift_query.fvecs'

if not os.path.exists(base_path):
    print("找不到数据集")
    exit()

#读取100万条数据 和 1条查询数据
raw_database=read_fvecs(base_path,N_TOTAL)
query_vector=read_fvecs(query_path,1)[0]

print(f"数据库加载完成：维度={DIM}，数据量={raw_database.shape[0]}")
print("计算 100万规模下的绝对真值")

gt_scores=np.dot(raw_database,query_vector)
true_top_indices=np.argsort(gt_scores)[::-1][:5]

print(f"\n{'m (子空间)':<10} | {'云端 Latency (ms)':<18} | {'Recall@5 (%)':<15}")
print("-"*55)
final_result=[]
for m in M_CANDIDATES:
    d_sub=DIM//m#计算子空间维度

    #OPQ正交旋转矩阵注入
    print(f"正在为m={m}寻来你OPQ正交旋转矩阵")
    opq=faiss.OPQMatrix(DIM,m)
    opq.train(raw_database[:100000])

    raw_rotated=opq.apply_py(raw_database)
    query_rotated=opq.apply_py(np.expand_dims(query_vector,axis=0))[0]

    train_data=raw_rotated[:100000]
    pq_engine=PQ_Engine(dimension=DIM,m_subspaces=m,k_centroids=K_CENTROIDS)
    plain_codebooks=pq_engine.train(train_data)
    
    #ASPE加密密码本
    crypto_engine=ASPE_Engine(dimension=d_sub)
    encrypto_codebooks=[]
    for i in range(m):
        sub_cipher_book=np.zeros_like(plain_codebooks[i])
        for j in range(K_CENTROIDS):
            #将第i段的第j个替身进行ASPE矩阵加密
            sub_cipher_book[j]=crypto_engine.encrypt_data(plain_codebooks[i][j])
        encrypto_codebooks.append(sub_cipher_book)

    
    #数据库数据量化
    quantized_database=np.zeros((N_TOTAL,m),dtype=np.int32)
    for i in range(m):
        sub_data=raw_rotated[:,i*d_sub:(i+1)*d_sub]#裁初数据的第i段
        index=faiss.IndexFlatL2(d_sub)
        index.add(plain_codebooks[i])#明文替身塞进树里
        #寻找最近的替身，拿到返回的index编号
        _,indices=index.search(sub_data,1)
        quantized_database[:,i]=indices.flatten()#存入量化数据库

    trapdoors=[]
    for i in range(m):
        q_sub=query_rotated[i*d_sub:(i+1)*d_sub]
        #QU段利用带随机因子的r的逆矩阵对查询进行扰动
        t_q=crypto_engine.encrypt_query(q_sub,r=BLIND_FACTOR)
        trapdoors.append(t_q)


    #CS端：密态盲算
    start_time=time.time()
    #构建查找表：云端在完全不解密的情况下，通过计算陷门与密文密码本的内积，还原出带有盲化银子的相对内积得分
    lookup_table=np.zeros((m,K_CENTROIDS))
    for i in range(m):
        for j in range(K_CENTROIDS):
            lookup_table[i,j]=np.dot(trapdoors[i],encrypto_codebooks[i][j])

    database_scores=fast_score_calc(m,N_TOTAL,lookup_table,quantized_database)

    top_5_indices=np.argsort(database_scores)[::-1][:5]
    end_time=time.time()

    latency_ms=(end_time-start_time)*1000
    intersection=len(set(true_top_indices)&set(top_5_indices))
    recall=(intersection/5)*100
    final_result.append((m,d_sub,latency_ms,recall))
    
print("\n\n" + "=" * 65)
print("=" * 65)
print(f"{'m (子空间)':<10} | {'D_sub (维)':<12} | {'Latency (ms)':<15} | {'Recall@5 (%)':<15}")
print("=" * 65)

for res in final_result:
    print(f"{res[0]:<12} | {res[1]:<14} | {res[2]:<15.2f} | {res[3]:<15.2f}")
print("=" * 65)

