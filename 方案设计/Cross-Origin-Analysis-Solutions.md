# 跨域问题分析与解决方案

## 核心澄清：跨域 ≠ 防 CSRF

> ⚠️ **跨域（CORS）和 CSRF 是两个完全不同的安全问题，解决的是不同的威胁模型。** 这是面试中最容易混淆的点。

| 维度 | 跨域（CORS） | CSRF |
| :--- | :--- | :--- |
| **防护目标** | 防止**恶意网站读取**你的 API 响应数据 | 防止**恶意网站借用你的身份**发起操作 |
| **攻击方向** | 攻击者网站 → 读你的数据 | 攻击者网站 → 用你的 Cookie 写你的数据 |
| **浏览器行为** | 默认**阻止**跨域请求的响应读取 | 默认**允许**跨域请求携带 Cookie |
| **解决机制** | CORS 响应头（服务端授权） | SameSite Cookie / CSRF Token / Referer 校验 |

**一句话总结**：
- **CORS 防的是"偷看"**：A 网站的 JS 能不能读到 B 网站 API 返回的数据
- **CSRF 防的是"冒用"**：A 网站能不能借用户浏览器的 Cookie 去调 B 网站的接口

---

## 一、什么是浏览器跨域？

### 同源策略（Same-Origin Policy）

同源策略是浏览器安全基石：**只有协议 + 域名 + 端口三者完全相同，才算同源**。不同源之间的资源访问会被浏览器限制。

| 当前页面 | 请求目标 | 是否同源 | 原因 |
| :--- | :--- | :--- | :--- |
| `https://app.com` | `https://app.com/api/users` | ✅ 同源 | 完全一致 |
| `https://app.com` | `http://app.com/api/users` | ❌ 跨域 | 协议不同 |
| `https://app.com` | `https://api.app.com/users` | ❌ 跨域 | 域名不同 |
| `https://app.com:8080` | `https://app.com:9090/api` | ❌ 跨域 | 端口不同 |
| `https://app.com` | `https://cdn.app.com/img.png` | ❌ 跨域 | 子域名也不同 |

### 跨域限制了什么？

| 资源类型 | 默认行为 | 说明 |
| :--- | :--- | :--- |
| **AJAX/Fetch 响应** | ❌ 阻止读取 | 请求能发出去，但浏览器拦截响应体 |
| **Cookie/LocalStorage** | ❌ 不共享 | 不同源的存储完全隔离 |
| **DOM 访问** | ❌ 阻止 | iframe 跨域无法操作对方 DOM |
| **图片/CSS/JS 加载** | ✅ 允许 | `<img>`、`<link>`、`<script>` 标签不受限 |
| **表单提交** | ✅ 允许 | ⚠️ 这就是 CSRF 能利用的原因！ |

> 💡 **关键认知**：跨域限制的是**浏览器对响应的读取**，不是阻止请求发送。请求实际上已经到达服务端并执行了，只是浏览器不让 JS 拿到响应结果。这也是为什么 CSRF 能成功——请求发了、Cookie 带了、服务端执行了，只是攻击者读不到响应而已。

---

## 二、跨域 vs CSRF 关系图解

```mermaid
graph TB
    subgraph CORS["跨域（CORS）"]
        C1["恶意网站 A 的 JS"] -->|"fetch('https://bank.com/api/balance')"| C2["浏览器发出请求"]
        C2 --> C3["服务端正常响应"]
        C3 -->|"❌ 浏览器拦截响应"| C4["A 的 JS 读不到数据"]
        C5["CORS 头允许"] -->|"✅ 放行响应"| C6["A 的 JS 读到数据"]
    end
    
    subgraph CSRF_P["CSRF 攻击"]
        D1["恶意网站 B 的隐藏表单"] -->|"自动提交 + 携带 Cookie"| D2["浏览器发出请求"]
        D2 --> D3["服务端收到合法 Cookie"]
        D3 -->|"✅ 执行转账操作"| D4["用户资金被盗"]
        D5["SameSite=Strict"] -->|"❌ 不携带 Cookie"| D6["服务端拒绝"]
    end
    
    style CORS fill:#e8f5e9,stroke:#4caf50
    style CSRF_P fill:#fff3e0,stroke:#ff9800
```

---

## 三、跨域问题解决方案

### 方案一：CORS 响应头（标准方案）⭐️

服务端在响应中添加 CORS 头，告诉浏览器"我允许这个源访问"：

```http
Access-Control-Allow-Origin: https://frontend.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE
Access-Control-Allow-Headers: Authorization, Content-Type
Access-Control-Allow-Credentials: true
```

#### 每条响应头含义

| 响应头 | 含义 | 配置要点 |
| :--- | :--- | :--- |
| `Access-Control-Allow-Origin` | 允许**哪个源**读取本响应。浏览器用请求的 `Origin` 头与之比对，不一致就拦截响应 | 只能写具体 Origin（如 `https://frontend.com`）或单独的 `*`；**不支持** `https://*.frontend.com` 这类通配符写法 |
| `Access-Control-Allow-Methods` | 允许跨域请求使用哪些 HTTP 方法 | 只在预检响应中出现；真实请求的方法不在名单内，预检直接失败 |
| `Access-Control-Allow-Headers` | **允许**（白名单）跨域请求**携带**哪些自定义请求头。是"允许带什么"，不是"必须带什么"——不带任何自定义头也照常访问 | 只在预检响应中出现：预检时浏览器通过 `Access-Control-Request-Headers` 声明想带的头，服务端用本头回答是否放行；带了名单外的头会被浏览器拦截并报 CORS 错误 |
| `Access-Control-Allow-Credentials` | 允许跨域请求携带 Cookie / HTTP 认证信息 | 与 `Allow-Origin: *` 互斥，必须搭配具体 Origin；前端也要显式声明（`fetch` 传 `credentials: 'include'`）才会真正带 Cookie |

> 💡 **生效范围**：`Allow-Origin`、`Allow-Credentials` 在预检响应和真实响应中都要有；`Allow-Methods`、`Allow-Headers`、`Max-Age` 只在预检响应中有意义。

#### 深入理解 Allow-Credentials（问题驱动）

**Q1：跨域请求默认带 Cookie 吗？**

**不带**，这是浏览器的防御性默认。Cookie 按域存储：用户在 `api.com` 登录过的 Cookie，`frontend.com` 页面里的 JS 发请求时浏览器默认不给带——否则任何恶意网站嵌段 JS 就能借用户身份调你的接口。

| 请求类型 | 默认带 Cookie？ |
| :--- | :--- |
| 同源请求（`frontend.com` → `frontend.com/api`） | ✅ 带 |
| 跨域请求（`frontend.com` → `api.com`） | ❌ 不带，即使浏览器里存着 `api.com` 的 Cookie |

**Q2：前端怎么让跨域请求带上 Cookie？**

显式声明，这是"第一把锁"：

```javascript
fetch('https://api.com/me', { credentials: 'include' })   // fetch 默认 'same-origin'，跨域不带
axios.get('https://api.com/me', { withCredentials: true }) // axios 默认 false，同样要显式开
```

**Q3：前端开了 `include`，为什么还是 401 或报 CORS 错误？**

因为带 Cookie 需要**两端同时点头**，串联电路缺一不可——前端声明（`include`）+ 服务端声明（`Allow-Credentials: true`）：

| 前端 `include` | 服务端 `Credentials: true` | 结果 |
| :--- | :--- | :--- |
| ❌ | ❌ | 请求不带 Cookie → 服务端 401（最常见的"跨域登录态丢失"） |
| ✅ | ❌ | Cookie 带过去了，但浏览器**丢弃响应**，JS 报 CORS 错误 |
| ❌ | ✅ | 请求仍不带 Cookie → 401 |
| ✅ | ✅ | 成功：带 Cookie + JS 能读响应 |

> 💡 **注意第 3 行**：`Allow-Credentials: true` 只是服务端的"放行声明"，它自己不会让请求凭空带 Cookie——带 Cookie 的动作始终由浏览器执行，前提是前端代码显式授权。服务端这把锁补的是另一件事：没有它，即使前端开了 `include`，浏览器也会把带凭证请求的响应整个拦截。

**Q4：为什么 `Allow-Origin: *` 和 `Allow-Credentials: true` 互斥？**

假设允许这个组合，攻击场景如下：

1. 用户登录了 `https://bank.com`，浏览器存有会话 Cookie
2. 用户访问恶意网站 `evil.com`，页面 JS 执行：

  ```javascript

  // 恶意网站也能开这个开关，include 不是可信前端的专利
  fetch('https://bank.com/api/transfer', {
    method: 'POST',
    credentials: 'include'
  })

  ```

3. 请求带着用户的 Cookie 到达 bank.com，服务端校验 CORS：`Allow-Origin: *` 意味着"任何源都允许"
4. 组合效果 = **世界上任何网站都能带着用户 Cookie 访问 bank.com 并读到响应**——CORS 防"偷看"的防线整个失效

所以规范强制：带凭证时必须**精确回显具体 Origin**。一句话理解：**`*` 是"匿名访问"的范围声明，credentials 是"实名访问"的身份通道，两者语义天然冲突**——要么对所有人开放但不带身份，要么带身份但只对点名的人开放。

#### Spring Boot 配置示例

```java
@Configuration
public class CorsConfig implements WebMvcConfigurer {
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
            // 只接受精确 Origin，不要用 *；配合 Credentials 时必须指定具体源
            .allowedOrigins("https://frontend.com")
            .allowedMethods("GET", "POST", "PUT", "DELETE")
            // 白名单语义：允许跨域请求"携带"哪些请求头，不是"必须带"；* 表示全部放行（开发期省事）
            // 生产建议显式列出实际用到的头，遵循最小权限：.allowedHeaders("Authorization", "Content-Type")
            .allowedHeaders("*")
            // 同意跨域请求带上 Cookie；此时 allowedOrigins 不能用 *
            .allowCredentials(true)
            // 预检结果缓存 1 小时，减少 OPTIONS 请求次数；生产建议 3600-86400，兼顾性能和策略更新及时性
            .maxAge(3600);
    }
}
```

#### 子域名场景：用 `allowedOriginPatterns`

`allowedOrigins` 只接受**精确 Origin**。写 `allowedOrigins("https://*.frontend.com")` 会被当成字面量字符串，和浏览器发来的 `Origin: https://a.frontend.com` 永远比对不上，**所有请求全部被 CORS 拦截**。Spring 5.3+（Boot 2.4+）提供了 `allowedOriginPatterns` 支持子域名匹配，且可与 `allowCredentials(true)` 共用——框架会把命中的具体 Origin 回显到 `Access-Control-Allow-Origin`：

```java
registry.addMapping("/api/**")
    // * 匹配任意子域名，如 https://app.frontend.com、https://h5.frontend.com
    // 注意：裸域 https://frontend.com 不在 *.frontend.com 的匹配范围内，需要的话单独加一项
    .allowedOriginPatterns("https://*.frontend.com", "https://frontend.com")
    .allowedMethods("GET", "POST", "PUT", "DELETE")
    .allowCredentials(true)
    .maxAge(3600);
```

> ⚠️ Spring 5.2 / Boot 2.3 及以下没有这个 API，只能自定义 `CorsFilter` 校验 Origin 白名单后动态回显。

#### 预检请求（Preflight）

对于非简单请求（如带 `Authorization` 头的 POST、自定义 Header），浏览器会先发一个 `OPTIONS` 请求确认服务端是否允许，通过后才发真实请求。

```mermaid
sequenceDiagram
    participant Browser as 浏览器
    participant Server as 服务端
    
    Browser->>Server: OPTIONS /api/users (预检请求)
    Note over Browser: 检查 CORS 头
    Server-->>Browser: Access-Control-Allow-Origin: https://frontend.com
    alt 预检通过
        Browser->>Server: POST /api/users (真实请求)
        Server-->>Browser: 200 OK + 响应数据
    else 预检失败
        Browser->>Browser: 阻止请求，抛出 CORS 错误
    end
```

#### ⚠️ CORS 常见踩坑

| 问题 | 原因 | 解决 |
| :--- | :--- | :--- |
| `Allow-Credentials: true` 时不能用 `*` | 规范要求 | 必须指定具体的 Origin |
| 预检请求缓存失效 | `max-age` 设置过短或未设置 | 合理设置 `maxAge`，减少 OPTIONS 请求 |
| 本地开发跨域 | 前后端端口不同 | 开发环境可用 Vite/Webpack proxy，生产用 Nginx |
| 通配符子域名配置不生效 | `allowedOrigins("https://*.example.com")` 是字面量匹配，永远命不中 | Spring 5.3+ 改用 `allowedOriginPatterns`；旧版本需自定义 CorsFilter 动态回显 |

### 方案二：Nginx 反向代理（生产首选）⭐️⭐️

让前端和 API 在同一个域名下，从根本上消除跨域：

```nginx
server {
    listen 443 ssl;
    server_name app.com;
    
    # 前端静态资源
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
    }
    
    # API 代理到后端
    location /api/ {
        proxy_pass http://backend-server:8080/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

**工作原理**：前端请求 `/api/users` → Nginx 转发到后端 → 浏览器看到的是同域请求 → **无跨域问题**。

#### 优点

- ✅ 彻底消除跨域，无需改任何代码
- ✅ 同时解决部分 CSRF 问题（同域后 SameSite 自然生效）
- ✅ 可统一做限流、日志、SSL 终止
- ✅ 隐藏后端真实地址，增强安全性

### 方案三：JSONP（已过时，了解即可）

利用 `<script>` 标签不受跨域限制的特性，服务端返回函数调用而非 JSON：

```javascript
// 前端
function handleData(data) { console.log(data) }
const script = document.createElement('script')
script.src = 'https://api.example.com/data?callback=handleData'
document.body.appendChild(script)

// 服务端返回
handleData({"name": "张三", "age": 25})
```

**缺点**：仅支持 GET、安全风险高（XSS）、已被 CORS 取代。**仅用于维护历史遗留系统**。

### 方案对比

| 方案 | 适用场景 | 优点 | 缺点 |
| :--- | :--- | :--- | :--- |
| **CORS** | 前后端分离、多端接入、第三方 API | 标准协议，灵活可控 | 需服务端配合，预检请求有开销 |
| **Nginx 反向代理** | ⭐️ 生产环境首选 | 彻底消除跨域，无需改代码 | 增加一层代理，运维复杂度略增 |
| **JSONP** | 历史遗留系统 | 兼容老浏览器 | 仅 GET，安全风险高，已废弃 |
| **WebSocket** | 实时通信场景 | 不受同源策略限制 | 仅适用于长连接场景 |

---

## 四、开发环境跨域处理

### Vite 代理配置

```javascript
// vite.config.js
export default defineConfig({
  server: {
    // 开发服务器代理配置，将前端请求转发到后端，避免跨域问题
    proxy: {
      // 匹配所有以 /api 开头的请求
      '/api': {
        // 后端服务的实际地址，代理会将请求转发到这个目标
        target: 'http://localhost:8080',
        // 修改请求头中的 Host 为目标地址，避免后端因 Host 不匹配而拒绝请求
        changeOrigin: true,
        // 路径重写：去掉请求路径中的 /api 前缀
        // 例如前端请求 /api/users → 转发到后端变为 /users
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
```

### Webpack DevServer 代理配置

```javascript
// vue.config.js / webpack.config.js
module.exports = {
  devServer: {
    // 开发服务器代理配置，原理与 Vite 相同，语法略有差异
    proxy: {
      // 匹配所有以 /api 开头的请求
      '/api': {
        // 后端服务的实际地址
        target: 'http://localhost:8080',
        // 修改请求头中的 Host 为目标地址
        changeOrigin: true,
        // 路径重写规则（对象形式，key 为正则匹配，value 为替换值）
        // 例如前端请求 /api/users → 转发到后端变为 /users
        pathRewrite: { '^/api': '' }
      }
    }
  }
}
```

> 💡 **研发日常**：开发环境用构建工具代理，生产环境用 Nginx 反向代理。**不要在开发环境配置 CORS 然后带到生产**，两者架构完全不同。

---

## 五、安全检查清单

| 检查项 | 状态 | 说明 |
| :--- | :--- | :--- |
| 生产环境使用 Nginx 反向代理 | ☐ | 优先于 CORS |
| CORS 不使用通配符 `*` | ☐ | 配合 Credentials 时必须指定具体源 |
| CORS 白名单最小化 | ☐ | 只允许可信的前端域名 |
| 预检请求合理缓存 | ☐ | `max-age` 设置为 3600-86400 |
| 敏感接口不使用 JSONP | ☐ | JSONP 已废弃，存在 XSS 风险 |
| 开发/生产跨域方案分离 | ☐ | 开发用代理，生产用 Nginx |
| HTTPS 全站启用 | ☐ | 防止中间人篡改 CORS 头 |

---

## 六、面试话术

> "跨域和 CSRF 是两个独立的安全问题。跨域（CORS）解决的是'恶意网站能否读取你的 API 响应'，通过服务端返回 CORS 响应头或 Nginx 反向代理解决；CSRF 解决的是'恶意网站能否借用用户的 Cookie 发起操作'，通过 SameSite Cookie、CSRF Token 解决。两者防护目标和机制完全不同，不能混淆。生产中推荐 Nginx 反向代理同时解决跨域和部分 CSRF 问题（同域后 SameSite 自然生效）。"

---

## 小结

- **跨域本质**：浏览器同源策略限制跨域响应的读取，请求本身不会被阻止
- **跨域 ≠ CSRF**：CORS 防"偷看"，CSRF 防"冒用"，两者独立
- **生产首选 Nginx 反向代理**：彻底消除跨域，同时增强安全性和可运维性
- **CORS 作为补充**：适用于多端接入、第三方 API 等无法同域的场景
- **JSONP 已废弃**：仅用于维护历史遗留系统

> 💡 **记忆口诀**：**同源三要素，协议域名端口齐；跨域防偷看，CSRF 防冒用；生产 Nginx 代，开发代理替；CORS 作补充，JSONP 已弃**。
