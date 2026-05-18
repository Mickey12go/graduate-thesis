import numpy as np
import faiss

class PQ_Engine:
    """
    量化乘积(PQ)
    功能：将高维空间切分为多个低维子空间，并在每个子空间内训练标准码本（便于查找）
    """
    def __init__(self,dimension,m_subspaces,k_centroids):
        #m_subspaces:子空间数量
        #k_centroids:替身数量（用K-Means算法找出最具代表性的标准长相）
        #替身数量-编号-比特宽度
        self.D=dimension
        self.m=m_subspaces

        #计算切分后，每个小段的维度
        if self.D % self.m!=0:
            raise ValueError("该维度不符合要求")
        self.d_sub = self.D // self.m

        self.k=k_centroids
        self.codebooks=[]#存放训练好的子码本
        print(f"配置：原维度={self.D},切分段数={self.m},段维度={self.d_sub},替身数={self.k}")

    def train(self, training_data):
        """
        K-means聚类生成子码本
        """
        self.codebooks=[]

        for i in range(self.m):
            #保留行，划分列
            sub_data=training_data[:,i*self.d_sub:(i+1)*self.d_sub]
            kmeans=faiss.Kmeans(d=self.d_sub,k=self.k,niter=20,verbose=False)
            #用FAISS找出最具代表性的k个对照
            kmeans.train(sub_data)
            self.codebooks.append(kmeans.centroids)
        print("全空间码本训练完成")
        return self.codebooks

#测试
if __name__ =="__main__":
    sample_n=10000
    DIM=64
    #FAISS库只认float32类型
    np.random.seed(42)
    raw_database=np.random.rand(sample_n,DIM).astype(np.float32)
    engine=PQ_Engine(dimension=DIM,m_subspaces=8,k_centroids=256)
    trained_codebooks=engine.train(raw_database)
    
    
    print("\n--- 实验结果验证 ---")
    print(f"共 {len(trained_codebooks)} 个子空间的码本。")
    print(f"第一个子空间码本的形状是: {trained_codebooks[0].shape}")
    
    # 验证维度对不对
    if trained_codebooks[0].shape == (256, 8):
        print("维度匹配 (256个替身，每个替身8维)")
    else:
        print("维度不匹配")
            