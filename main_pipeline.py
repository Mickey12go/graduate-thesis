import numpy as np
import faiss
import time

from core_aspe import ASPE_Engine
from core_pq import PQ_Engine

DIM=128 #原始向量维度
K_CENTROIDS=256 #每段找的替身数
N_SAMPLES=10000 #压测数据量
BLIND_FACTOR=2.0 #ASPE盲化因子

#1.生成数据与前置真值计算
print(f"维度={DIM},数据量={N_SAMPLES}")

np.random.seed(42)
raw_database=np.random.rand(N_SAMPLES,DIM).astype(np.float32)

np.random.seed(100)
query_vector=np.random.rand(DIM).astype(np.float32)

#算出真值内积
gt_scores=np.dot(raw_database,query_vector)
true_top_indices=np.argsort(gt_scores)[::-1][:5]

#2.遍历循环m，进行消融实验
m_candidates=[4,8,16,32,64]
final_result=[]

for m in m_candidates:
    d_sub=DIM//m
    #DO端：训练与加密
    #1.训练明文密码本
    pq_engine=PQ_Engine(dimension=DIM, m_subspaces=m, k_centroids=K_CENTROIDS)
    plain_codebooks=pq_engine.train(raw_database)

    #2.对密码本进行ASPE加密
    crypto_engine=ASPE_Engine(dimension=d_sub)
    encrypto_codebooks=[]
    for i in range(m):
        sub_cipher_book=np.zeros_like(plain_codebooks[i])
        for j in range(K_CENTROIDS):
            sub_cipher_book[j]=crypto_engine.encrypt_data(plain_codebooks[i][j])
        encrypto_codebooks.append(sub_cipher_book)

    #将原始向量数据压缩成m个整数编号（量化过程）
    quantized_database=np.zeros((N_SAMPLES,m),dtype=np.int32)

    for i in range(m):
        sub_data=raw_database[:,i*d_sub:(i+1)*d_sub]

        #用FAISS
        index=faiss.IndexFlatL2(d_sub)
        index.add(plain_codebooks[i])

        _, indices=index.search(sub_data,1)
        quantized_database[:,i]=indices.flatten()

    #3.QU加密、云端盲算
    #QU端加密查询
    trapdoors=[]
    for i in range(m):
        q_sub=query_vector[i*d_sub:(i+1)*d_sub]
        t_q=crypto_engine.encrypt_query(q_sub, r=BLIND_FACTOR)
        trapdoors.append(t_q)

    #CS端：密态盲算
    start_time=time.time()

    #1.构建查表求和的查找表
    #1.建立内积查表：云端有陷门+加密字典
    #用表格给每个子空间里，查询陷门和256个替身的密文打分
    lookup_table=np.zeros((m,K_CENTROIDS))
    for i in range(m):
        for j in range(K_CENTROIDS):
            #密文点乘，底层的ASPE矩阵与逆矩阵抵消，算出放大r倍的真实内积
            lookup_table[i,j]=np.dot(trapdoors[i],encrypto_codebooks[i][j])

    #2.给数据库里的记录算总分，算的是非对称距离计算ADC，云端只需要去刚刚建好的表里把分数加起来
    database_scores=np.zeros(N_SAMPLES)
    for idx in range(N_SAMPLES):
        score=0
        for i in range(m):
            #数据存储是以标号形式存在
            #取出这条数据在第i个子空间的替身编号
            score+=lookup_table[i,quantized_database[idx,i]]
        database_scores[idx]=score
    #3.排序，找出得分最高的：内积得分越大，说明向量越相似
    top_5_indices=np.argsort(database_scores)[::-1][:5]#取前5名
    end_time=time.time()
    latency_ms=(end_time-start_time)*1000

    #评估
    intersection=len(set(true_top_indices)&set(top_5_indices))
    recall=(intersection/5)*100
    final_result.append((m,d_sub,latency_ms,recall))

print("\n\n" + "=" * 65)
print("=" * 65)
print(f"{'m (子空间)':<10} | {'D_sub (维)':<12} | {'Latency (ms)':<15} | {'Recall@5 (%)':<15}")
print("-" * 65)

for res in final_result:
    print(f"{res[0]:<12} | {res[1]:<14} | {res[2]:<15.2f} | {res[3]:<15.2f}")

print("=" * 65)
print("\nLocal:finish")











