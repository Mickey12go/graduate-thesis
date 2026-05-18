import numpy as np

print("=== 恭喜！系统环境运转正常 ===")

# 1. 模拟生成一个 4维 的小向量 (你的明文数据)
plain_text_vector = np.array([1.5, 2.0, 3.1, 4.2])
print(f"你的明文向量是: {plain_text_vector}")

# 2. 模拟生成一个 4x4 的随机可逆矩阵 (你的私钥 M)
np.random.seed(42)  # 固定随机种子
private_key_matrix = np.random.randn(4, 4)

# 3. 模拟加密操作：矩阵点乘 (Mx)
encrypted_vector = np.dot(private_key_matrix, plain_text_vector)
print(f"加密后的乱码是: {encrypted_vector}")

print("================================")