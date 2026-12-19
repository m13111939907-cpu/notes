### 对于调整参数的方法
#### 全量 Fine-tune 成本昂贵
由此引入替代方案：
#### adapt tuning 在模型中加入adapter层： 
冻结原来的参数，只更新adapter层。意思是在transformer层的输出为输入然后先压扁再还原，比如从4096->64->4096
- 为什么要先压扁再还原？ 
因为要训练的参数量就是两个投影矩阵的大小：4096×64 + 64×4096 ≈ 52 万。假设 32 层、每层放 2 个 Adapter，总共约 3350 万参数，还不到 7B 模型的 0.5%。m 就是旋钮：m 越大，表达能力越强，但参数和计算也越多；m 太小，学不到东西。
- 它为什么能用这么少的参数学会新任务？
因为预训练模型已经懂语言了，微调要改的只是“往哪个方向用这些知识”，这个调整量本身不需要很大。
代价就是文中说的推理变慢：Adapter 是串联在网络里的新层，每个 token、每一层都要多算这一步

#### Prefix Tuning
- 原理： 在每一段的token前面加上一段向量，只需要额外训练这段向量，LM就可以学到这段代表的含义，比如LM看到这段向量就知道这是做文本分类的任务。
- 细节： 是在每一层的注意力后都加上前缀通道
参数量也很少： 32 层 × 20 个 prefix token × 4096 维 × 2（K 和 V）≈ 524 万。
代价： 如果通道向量的位置占的越多，那么你的真实输入就越少（占用你的上下文），但是占的越多说明引导性越强。

### LoRA 理论
关于有一篇论文中提到了， 对于参数矩阵，即使在低维空间中调整参数，那么效果出奇的好， 说明优秀的解本来就存在于规模小的空间中。
同样的思想，对于模型的权重，我们的更新量是低秩的，秩的含义就是矩阵中独立的方向，表明需要调整的方向其实很小。

- LoRA 的优点
一个底座，多个任务卡带 ： 如果有多个小任务需要做，不用把模型底座全部复制，只需要把LoRA矩阵切换掉，大概几十MB。
节约优化器代价： 对于优化器来说每一步参数状态都会存两份，如果是7 B，会消耗几十GB 显存
但是LoRA ，只有几百万参数。 
与其他的训练技术不冲突，可以组合起来， 因为只是改变了模型的参数更新的方式。
- LoRA 原理： 
W₀ + ΔW = W₀ + BA. 微调后的权重 = 原权重 + 修正量,
h = W₀x + BAx. 实际计算时不用先拼矩阵，输入 x 分两条路走，主路算 W₀x，旁路先算 Ax（压到 r 维）再算 B 乘它（撑回 d 维），两条路结果相加。

在开始训练时，对 A 使用随机高斯初始化，对 B 使用零初始化，然后使用 Adam 进行优化。

- 一般用于Transformer
注意力模块有四个权重矩阵：Wq 生成查询（我想找什么）、Wk 生成键（我的标签）、Wv 生成值（我提供的内容）、Wo 把多个注意力头的输出合并。原论文的做法是只给这四个矩阵挂 LoRA，MLP 全部冻结。

但是现在的实验中： 经常把 q、k、v、o 加上 MLP 的 gate、up、down 全部挂上 LoRA，参数多一些，效果通常更好。
参数数量计算公式： Θ = 2 × L_LoRA × d_model × r


- 训练流程： 
    找到目标层 → 把它替换成“原层 + LoRA 旁路”的包装层 → 冻结原参数，只训练旁路。
1. 找到目标层： 
target_modules：按名字找层，模型内部每个模块都有名字，
比如第 5 层的注意力查询投影叫 
model.layers.5.self_attn.q_proj。
target_modules=["q_proj", "v_proj"] 
意思就是：遍历模型所有模块，名字以 q_proj 或 v_proj 结尾的，全部挂上 LoRA。32 层模型这样一挂，就是 64 个 LoRA 模块。
代码里用正则 re.fullmatch 做匹配，本质就是字符串匹配，没什么神秘的。现在的 peft 还支持写 "all-linear"，表示给所有 Linear 层都挂上，这是目前很常见的配置。

2. 替换
对于每一个找到的目标层进行LoRA的替换

code 

class LoraLayer:
    def __init__(
        self,
        r: int, # LoRA 的秩
        lora_alpha: int, # 归一化参数
        lora_dropout: float, # LoRA 层的 dropout 比例
        merge_weights: bool, # eval 模式中，是否将 LoRA 矩阵的值加到原权重矩阵上
    ):
        self.r = r
        self.lora_alpha = lora_alpha
        # Optional dropout
        if lora_dropout > 0.0:
            self.lora_dropout = nn.Dropout(p=lora_dropout)
        else:
            self.lora_dropout = lambda x: x
        # Mark the weight as unmerged
        self.merged = False
        self.merge_weights = merge_weights
        self.disable_adapters = False


- 解释： 
Linear 类同时继承 nn.Linear 和 LoraLayer，意思是它对外看起来还是一个普通 Linear 层（有 weight、bias、in_features、out_features），内部额外多了 LoRA 旁路。关键几行：

self.lora_A = nn.Linear(in_features, r, bias=False)   # 4096 → 8
self.lora_B = nn.Linear(r, out_features, bias=False)  # 8 → 4096
self.scaling = self.lora_alpha / self.r               # 32/8 = 4
self.weight.requires_grad = False                      # 冻结原权重

- 解释： 
reset_parameters() 负责初始化：A 随机、B 全零，保证一开始修正量为零。fan_in_fan_out 是给 GPT-2 那种权重转置存储的特殊模型用的开关，普通模型不用管。

-  forward：三个分支
公式 h = W₀x + scaling × B(Ax) 的实现

def forward(self, x: torch.Tensor):
        if self.disable_adapters:
            if self.r > 0 and self.merged:
                self.weight.data -= (
                    transpose(self.lora_B.weight @ self.lora_A.weight, self.fan_in_fan_out) * self.scaling
                )
                self.merged = False

            return F.linear(x, transpose(self.weight, self.fan_in_fan_out), bias=self.bias)
        '''主要分支'''
        elif self.r > 0 and not self.merged:
            result = F.linear(x, transpose(self.weight, self.fan_in_fan_out), bias=self.bias)
            if self.r > 0:
                result += self.lora_B(self.lora_A(self.lora_dropout(x))) * self.scaling
            return result
        else:
            return F.linear(x, transpose(self.weight, self.fan_in_fan_out), bias=self.bias)

三个分支对应三种状态：

- 禁用适配器（disable_adapters）：只算原层。如果之前合并过，要先把合并进去的修正量减回来，避免重复计算。
- 正常训练/推理（r>0 且未合并）：主路算原层输出，旁路算 lora_B(lora_A(dropout(x))) × scaling，两者相加。形状变化是 x 的 4096 维 → A 压到 8 维 → B 撑回 4096 维。dropout 只作用在旁路输入上，训练时随机丢弃一部分，防过拟合；推理时自动关闭。
- 已合并（else 分支）：修正量已经加进 weight 里了，直接算原层就行，再加旁路就重复了。

解释代码： 
加载部分：AutoTokenizer 负责把文字切成 token，AutoModel 加载底座。trust_remote_code=True 是允许执行模型仓库自带的代码，ChatGLM2 当年需要这个，但这有安全风险，现在的主流模型一般不需要，能不用就不用。device_map="auto" 是自动把模型分配到可用 GPU 上。

中间那几行设置：gradient_checkpointing_enable() 是用重算换显存，训练时不保存全部中间激活值，反向传播时再算一遍，慢一点但省很多显存；enable_input_require_grads() 是配合它的，因为底座冻结后梯度链容易断，需要让输入层也参与梯度传递；use_cache=False 是关掉推理用的 KV Cache，训练时用不上还占显存。is_parallelizable 那两行是 ChatGLM 的历史遗留写法，现在基本不用写了。

LoraConfig 就是你调的旋钮：任务类型是因果语言模型（预测下一个词）、r=8、alpha=32（scaling=4）、dropout=0.1。原文说 ChatGLM 不用指定 target_modules，是因为 peft 内置了常见模型的默认目标层映射；换成不认识的模型就得自己写。现在写 Qwen、Llama 这类模型，我建议显式写 target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"]，把注意力和 MLP 全挂上。

get_peft_model(model, peft_config) 一行就完成前面讲的全部替换和冻结。之后建议加一行 model.print_trainable_parameters()，它会打印可训练参数占比，看到类似 0.06% 就说明挂对了，这是你以后每次微调都要做的检查。

最后 Trainer 负责训练循环：喂数据、算 loss、反向传播、更新 A 和 B。data_collator 负责把一批样本拼齐、填充到等长、生成 labels。原文省略了 training_args，里面其实是学习率、batch size、训练轮数这些关键设置，真正写项目时这部分和数据处理才是工作量大头，LoRA 本身的配置反而只有几行。

一句话总结全部代码：peft 按名字找到目标 Linear 层，换成带旁路的包装层，冻结原权重，训练时只更新 A 和 B，前向计算就是主路加旁路。