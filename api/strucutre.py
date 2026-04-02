from rdkit import Chem
from rdkit.Chem import Draw

# 分散蓝56的SMILES结构
smiles = 'BrC1=CC2=C(C(=C1)C(=O)N2)N(C)C3=CC(=C(C(=C3)O)N)O'

# 生成分子对象
mol = Chem.MolFromSmiles(smiles)

# 绘制2D结构并显示
img = Draw.MolToImage(mol)
img.show()

# 保存为PNG文件
img.save("disperse_blue_56_structure.png")
