import numpy as np

class ASPE_Engine:
    """
    非对称标量积保留加密(ASPE)核心引擎
    功能：生成私钥、加密数据向量、加密查询陷门
    """
    def __init__(self, dimension):
        """
        初始化：当引擎启动时，自动生成密钥
        dimension:向量的维度
        """
        self.dim=dimension
        #1.生成数据拥有者(DO)的私钥：使用正态分布生成随机数，确保矩阵的复杂度
        self.M=np.random.randn(self.dim,self.dim)

        #2.生成矩阵的逆矩阵
        self.M_inv=np.linalg.inv(self.M)
        print(f"ASPE初始化成功")

    def encrypt_data(self,x):
        """
        公式E(x)=Mx
        将原始向量x转化为密文
        """
        encrypted_x=np.dot(self.M, x)
        return encrypted_x

    def encrypt_query(self, q, r=1.0):
        """
        陷门生成逻辑：E(q)=r * q * M^-1(瞒住云端服务器的)
        加入随机盲化因子r-->IND-CPA安全性
        """
        trapdoor_q = r*np.dot(q, self.M_inv)
        return trapdoor_q
        #查询是云端服务器将 密文*陷门 

#测试
if __name__ =="__main__":
    DIM=64
    crypto_engine=ASPE_Engine(dimension=DIM)
    #模拟
    x_real=np.random.rand(DIM)#真实数据x
    q_real=np.random.rand(DIM)#查询向量q

    r_factor=2.5

    #执行加密 数据拥有者DO
    x_cipher=crypto_engine.encrypt_data(x_real)
    q_trapdoor=crypto_engine.encrypt_query(q_real,r=r_factor)

    #云端加密 
    cloud_result=np.dot(q_trapdoor,x_cipher)

    #明文计算，真实内积
    true_result=r_factor*np.dot(q_real,x_real)

    print("\n--- 实验结果验证 ---")
    print(f"云端密文盲算结果 : {cloud_result:.8f}")
    print(f"本地明文真实结果 : {true_result:.8f}")

    # np.isclose 用来判断两个带小数点的数是不是极其接近 (由于计算机浮点数极小误差)
    if np.isclose(cloud_result, true_result):
        print("\n 验证成功！数学同态性成立，密文算出来的距离完全正确！")
    else:
        print("\n 验证失败，请检查代码。")


