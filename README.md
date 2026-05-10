# HuggingFace 下载 & GitHub 加速克隆工具

下载huggingface下载脚本，最好在32，30服务器上进行下载，服务器带宽大

---

## 一、HuggingFace 数据集下载

使用方法：运行run.sh 参数是每个数据集id，可以是一个也可以是多个

```bash
./run.sh hf "xxxxx" "xxxxx"
```

案例：
```bash
./run.sh hf "nanonets/long_sparse_unstructured_table" "nanonets/long_sparse_structured_table"
```

> 兼容旧用法，直接传数据集id也可以：
> ```bash
> ./run.sh "nanonets/long_sparse_unstructured_table"
> ```

## 二、HuggingFace 模型下载

```bash
./run.sh model "模型id"
```

案例：
```bash
./run.sh model "bert-base-chinese"
```

## 三、GitHub 加速克隆

通过镜像加速从GitHub克隆仓库（适合国内网络环境）。

### 基本用法

```bash
./run.sh git <仓库地址> [选项]
```

或直接使用Python：
```bash
python clone_github.py <仓库地址> [选项]
```

### 支持的仓库格式

| 格式 | 示例 |
|------|------|
| owner/repo | `facebookresearch/llama` |
| HTTPS URL | `https://github.com/facebookresearch/llama` |
| SSH URL | `git@github.com:facebookresearch/llama.git` |

### 选项

| 参数 | 说明 |
|------|------|
| `-b, --branch` | 指定克隆的分支（默认: 仓库默认分支） |
| `-d, --depth` | 克隆深度（默认: 1 浅克隆，设为 0 完整克隆） |
| `-o, --output` | 指定输出目录（默认: 当前目录下的仓库名） |
| `-h, --help` | 显示帮助信息 |

### 使用案例

```bash
# 克隆仓库（浅克隆，默认depth=1）
./run.sh git facebookresearch/llama

# 完整克隆
./run.sh git facebookresearch/llama -d 0

# 指定分支克隆
./run.sh git facebookresearch/llama -b main

# 指定输出目录
./run.sh git facebookresearch/llama -o ./my_llama

# 使用完整URL
./run.sh git https://github.com/facebookresearch/llama

# 克隆多个仓库
./run.sh git owner1/repo1 owner2/repo2
```

### 内置加速镜像

工具内置多个GitHub加速镜像，会按优先级自动尝试，全部失败后会自动回退到直连GitHub。

---

## 运行模式汇总

| 命令 | 模式 |
|------|------|
| `./run.sh hf "xxx"` | HuggingFace 数据集下载 |
| `./run.sh dataset "xxx"` | HuggingFace 数据集下载 |
| `./run.sh model "xxx"` | HuggingFace 模型下载 |
| `./run.sh git "xxx"` | GitHub 加速克隆 |
| `./run.sh "xxx"` | 兼容旧用法，默认下载数据集 |
