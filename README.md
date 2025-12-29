# rplidar_ros2

ROS2用RPLiDARドライバーパッケージです。本プロジェクトではRPLiDAR C1を中心にサポートしています。

## 概要

このパッケージは以下の機能を提供します：

- RPLiDAR C1レーザースキャナーのROS2ドライバー
- 高精度レーザースキャンデータの取得（最大4000サンプル/秒）
- RVizによる可視化サポート
- 静的TF変換サポート
- 複数の名前空間対応

## RPLiDAR C1仕様

- **測定距離**: 0.1m～12m
- **角度分解能**: 1°
- **測定頻度**: 最大10Hz
- **ボーレート**: 460800bps
- **インターフェース**: USB（シリアル通信）
- **回転速度**: 600rpm

## 使用方法

### 基本的な起動

```bash
# RPLiDAR C1ノード起動
ros2 launch rplidar_ros2 rplidar_c1.launch.py

# RVizでの可視化込み起動
ros2 launch rplidar_ros2 view_rplidar_c1.launch.py

# TF変換込み起動（実機統合用）
ros2 launch rplidar_ros2 rplidar_c1_with_tf.launch.py
```

### launchファイル

#### `rplidar_c1.launch.py`

RPLiDAR C1の基本ドライバーを起動します。

**パラメータ：**

| パラメータ | デフォルト値 | 説明 |
|-----------|-------------|------|
| `serial_port` | `/dev/ttyUSB0` | シリアルポート |
| `serial_baudrate` | `460800` | ボーレート（C1専用） |
| `frame_id` | `laser` | レーザーフレームID |
| `inverted` | `false` | スキャン方向反転 |
| `angle_compensate` | `true` | 角度補正有効 |
| `scan_frequency` | `10.0` | スキャン頻度（Hz） |

**使用例：**

```bash
# デフォルト設定で起動
ros2 launch rplidar_ros2 rplidar_c1.launch.py

# 異なるシリアルポートを指定
ros2 launch rplidar_ros2 rplidar_c1.launch.py serial_port:=/dev/ttyUSB1

# スキャン頻度を変更
ros2 launch rplidar_ros2 rplidar_c1.launch.py scan_frequency:=5.0
```

#### `rplidar_c1_with_tf.launch.py`

RPLiDAR C1ドライバーと静的TF変換を含む統合起動です。

**パラメータ：**

| パラメータ | デフォルト値 | 説明 |
|-----------|-------------|------|
| `real_ns` | `real_robot` | ロボット名前空間 |
| `serial_port` | `/dev/ttyUSB0` | シリアルポート |
| `serial_baudrate` | `460800` | ボーレート |
| `frame_id` | `laser` | レーザーフレームID |
| `use_sim_time` | `false` | シミュレーション時間使用 |

**含まれるノード：**
- RPLiDAR C1ノード
- Static TF Publisher (base_link → laser)

**使用例：**

```bash
# 実機統合システムで起動
ros2 launch rplidar_ros2 rplidar_c1_with_tf.launch.py

# カスタム名前空間で起動
ros2 launch rplidar_ros2 rplidar_c1_with_tf.launch.py real_ns:=my_robot

# シミュレーション時間モード
ros2 launch rplidar_ros2 rplidar_c1_with_tf.launch.py use_sim_time:=true
```

#### `view_rplidar_c1.launch.py`

RPLiDAR C1とRViz可視化を同時起動します。

**使用例：**

```bash
# データ可視化で起動
ros2 launch rplidar_ros2 view_rplidar_c1.launch.py
```

## パラメータ詳細

### RPLiDAR C1専用設定

```yaml
rplidar_node:
  ros__parameters:
    serial_port: '/dev/ttyUSB0'      # C1接続ポート
    serial_baudrate: 460800          # C1専用ボーレート（固定）
    frame_id: 'laser'                # TFフレーム名
    inverted: false                  # 通常は反転しない
    angle_compensate: true           # 角度補正（推奨有効）
    scan_frequency: 10.0             # 最大10Hz
```

## データ取得と確認

### トピック情報

```bash
# スキャンデータの確認
ros2 topic echo /scan

# スキャン情報表示
ros2 topic info /scan
```

### レーザースキャンデータ仕様

- **メッセージタイプ**: `sensor_msgs/msg/LaserScan`
- **スキャン範囲**: 0～360度
- **距離範囲**: 0.1m～12m
- **パブリッシュレート**: 最大10Hz

### データ例

```bash
# 基本情報確認
ros2 topic hz /scan          # パブリッシュ頻度確認
ros2 topic bw /scan          # データ帯域幅確認
ros2 topic echo /scan --once # 1回だけデータ表示
```

## ハードウェア設定

### シリアルポート設定

```bash
# デバイス確認
ls -l /dev/ttyUSB*

# 権限設定
sudo chmod 666 /dev/ttyUSB0

# 永続的権限設定（udevルール）
sudo usermod -a -G dialout $USER
```

### USB接続確認

```bash
# USB接続確認
lsusb | grep CP210

# 期待される出力例:
# Bus 001 Device 005: ID 10c4:ea60 Silicon Labs CP210x UART Bridge
```

## TF変換設定

RPLiDAR C1をロボットシステムに統合する際のTF設定：

```bash
# 手動TF設定（テスト用）
ros2 run tf2_ros static_transform_publisher 0 0 0.1 0 0 0 base_link laser
```

### 統合システムでのTF構造

```
base_link (ロボットベース)
    └── laser (RPLiDARセンサー位置)
```

## トラブルシューティング

### シリアル通信エラー

```bash
# ポート使用状況確認
sudo lsof /dev/ttyUSB0

# ドライバー再起動
sudo rmmod cp210x && sudo modprobe cp210x
```

### データが取得できない場合

1. **ポート確認**
   ```bash
   ls -l /dev/ttyUSB*
   ```

2. **権限確認**
   ```bash
   sudo chmod 666 /dev/ttyUSB0
   ```

3. **ボーレート確認**
   - C1は460800bps固定

4. **ハードウェア確認**
   - USB接続を確認
   - 電源供給を確認

### RVizで表示されない場合

1. **フレーム設定確認**
   - Fixed Frame: `laser`
   - LaserScanのTopicを`/scan`に設定

2. **TF確認**
   ```bash
   ros2 run tf2_tools view_frames.py
   ```

### 高CPU使用率の場合

1. **スキャン頻度を下げる**
   ```bash
   ros2 launch rplidar_ros2 rplidar_c1.launch.py scan_frequency:=5.0
   ```

2. **角度補正を無効化**（精度は下がる）
   ```bash
   ros2 param set /rplidar_node angle_compensate false
   ```

## 依存関係

### システム要件
- Ubuntu 22.04 + ROS2 Humble
- RPLiDAR C1ハードウェア
- USB-Serialドライバー（cp210x）

### ROS2パッケージ
- rclcpp
- sensor_msgs
- std_srvs
- tf2_ros（TF使用時）
- rviz2（可視化時）

### システムパッケージ
```bash
sudo apt install ros-humble-rviz2 ros-humble-tf2-tools
```

## 開発者向け

### ビルド方法

```bash
cd ~/ros2_ws
colcon build --packages-select rplidar_ros2
source install/setup.bash
```

### ノード情報

- **実行可能ファイル**: `rplidar_node`
- **メインファイル**: `src/node.cpp`
- **SDK**: `sdk/` ディレクトリ（Slamtec公式SDK）

### カスタマイズ

- パラメータ調整: `launch/rplidar_c1.launch.py`
- RViz設定: `rviz/rplidar.rviz`