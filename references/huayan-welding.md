# 焊接主题的内容边界（只在相关主题读取）

## 已确认研究定位

用户关注基于局部几何/矢量特征的免示教焊缝识别。完整系统可按焊前识别、焊中跟踪、焊后检测组织，但研究核心是位置识别。识别位置后仍需坐标转换、焊枪姿态、工艺规划、逆解、碰撞与可达性检查。不能把“提取曲线”称作已完成自动焊接。

当前参照的融合路线：采集RGB-D → 图像语义分割区分零件 → 从掩膜相接区域粗定位边缘 → 结合深度重建并扩展ROI，保留两侧表面 → 在ROI内用LOBB精提取 → 密度整理/关键点选择 → 曲线拟合与采样。ROI粗定位在LOBB之前。纯点云方案是另一种路线，不能与这条顺序混淆。

## 几何对象与特征

- 边界是表面终止；折痕是表面方向变化；角点是边线转角/交汇；端点是开曲线范围结束。外轮廓、孔边、单件折弯与扫描缺口都可能是非目标线。
- 质心偏移δ = ‖C-p‖：C是邻居坐标均值，非盒子中心。原方法δ>λZ，Z为最近邻距离。
- LOBB中心偏移d = ‖J-G‖：局部坐标Q投影到盒面J=(x_Q,y_Q,h)，盒面中心G=(l/2,w/2,h)。原生数学式d=√[(x_Q-l/2)²+(y_Q-w/2)²]。
- 相对厚度f=h/√(l²+w²)，度量表面邻域的空间分布，不是金属板厚或切开后的焊缝截面。曲率、噪声、邻域过大也会响应。
- 最大角间隙g基于邻居在局部切平面的方向角，含首尾绕回间隙，不是法向夹角。孔边、外边、缺测均可响应。
- s是边点邻域盒子三边长标准差，m=(l+w+h)/3；论文称corner entropy，但不是Shannon熵。需要控制尺度，s小不是通用角点充分条件。
- 方向角点法按论文局部曲率方向矢量聚类，比较组均值夹角和点数差。图示箭头只是类比，不保证算法特征是边线切向，需处理符号和退化。
- 平滑闭环可无角点/几何端点，但需选起焊点，不能强行接角点就认定存在焊缝。

## 场景与证据

T形内角、搭接台阶、角接内外轮廓在可见和可分辨前提下可提供几何线索。齐平无可分辨接缝、深槽遮挡、反光缺测不保证可检；多层多道需要额外截面与填充/焊道规划。焊后工件照片仅说明结构，不证明焊前识别成功。外观检测不能替代内部缺陷检测。

资料基础（使用时根据实际来源核对，不将它们强制用于所有主题）：
1. Ahmed et al., Edge and Corner Detection for Unorganized 3D Point Clouds with Application to Robotic Welding, IROS 2018，arXiv:1809.10468。
2. Zhang et al., A Feature Extraction Approach Over Workpiece Point Clouds for Robotic Welding, IEEE TASE22:75–84, 2025，DOI:10.1109/TASE.2023.3345868，2024提前在线。
3. Gao et al., A Method of D-Type Weld Seam Extraction Based on Point Clouds, IEEE Access9:65401–65410,2021，DOI:10.1109/ACCESS.2021.3076006。实验孔口轮廓不能外推任意无间隙内部接合线。
4. Zhang et al., A novel weld seam extraction method with semantic segmentation and point cloud feature for irregular structure workpieces, RCIM95:102987,2025，DOI:10.1016/j.rcim.2025.102987。

本对话9次采集分析是探索性结果，不固化为skill的未来性能承诺；输入包、真值、标定等每次重新检查。
